"""The producer/reviewer pipeline engine.

Reproduces the baseline repository's interactive loop, generalized over an
arbitrary per-task model assignment:

    for iteration in 1..N:                 # review rounds
        for retry in 1..M:                 # regeneration attempts
            artifact = producer(prompt + reviewer feedback)
            if validator(artifact): break  # shape gate, as in the baseline
        verdict = reviewer(artifact)
        if verdict startswith APPROVED: accept and stop
        else: feedback = verdict; next iteration
    else: fall back to the longest valid rejected artifact  # baseline behavior

Configuration 1 instantiates this with one model for all nine tasks. C2 swaps
the model map; C3 additionally attaches a controller (see ``controller`` hook).
Everything the run depends on is recorded to disk so the run is reproducible
and auditable.
"""

from __future__ import annotations

import dataclasses
import json
import pathlib
import time
import traceback
from typing import Any, Callable

from crewai import Agent, Crew, Task
from crewai.llm import LLM

from .config import CaseStudy, ModelSpec, RunConfig, friendly_llm_error
from .ollama_models import ensure_context_model
from .tasks import TASK_ORDER, TASKS, TaskSpec, review_prompt, SIX_STEP_TASKS, SIX_STEP_ORDER
from .validators import strip_thought_block
from .verdicts import reviewer_approved, reviewer_feedback

Hook = Callable[[str, str, dict[str, Any]], str | None]


@dataclasses.dataclass
class Attempt:
    """One producer call inside one review round."""

    iteration: int
    retry: int
    valid: bool
    chars: int
    seconds: float
    prompt_tokens: int
    completion_tokens: int
    error: str | None = None


@dataclasses.dataclass
class ReviewRound:
    """One reviewer verdict on one candidate artifact."""

    iteration: int
    approved: bool
    verdict: str
    seconds: float
    prompt_tokens: int
    completion_tokens: int


@dataclasses.dataclass
class TaskResult:
    task_id: str
    name: str
    model: str
    artifact: str
    approved: bool
    fallback_used: bool
    iterations_used: int
    attempts: list[Attempt]
    reviews: list[ReviewRound]
    seconds: float

    @property
    def prompt_tokens(self) -> int:
        return sum(a.prompt_tokens for a in self.attempts) + sum(
            r.prompt_tokens for r in self.reviews
        )

    @property
    def completion_tokens(self) -> int:
        return sum(a.completion_tokens for a in self.attempts) + sum(
            r.completion_tokens for r in self.reviews
        )

    def to_dict(self) -> dict[str, Any]:
        d = dataclasses.asdict(self)
        d.pop("artifact")
        d["artifact_chars"] = len(self.artifact)
        d["prompt_tokens"] = self.prompt_tokens
        d["completion_tokens"] = self.completion_tokens
        return d

    @classmethod
    def from_dict(cls, d: dict[str, Any], artifact: str) -> "TaskResult":
        """Rebuild a record written by :meth:`to_dict`, for resuming a killed run.

        ``artifact`` is supplied separately because ``to_dict`` stores only its
        length; the text is read back from the run's artifacts directory.
        ``prompt_tokens``/``completion_tokens`` are derived properties and are
        dropped here so they stay consistent with the attempt/review lists.
        """
        return cls(
            task_id=d["task_id"],
            name=d["name"],
            model=d["model"],
            artifact=artifact,
            approved=d["approved"],
            fallback_used=d["fallback_used"],
            iterations_used=d["iterations_used"],
            attempts=[Attempt(**a) for a in d.get("attempts", [])],
            reviews=[ReviewRound(**r) for r in d.get("reviews", [])],
            seconds=d["seconds"],
        )


def _build_llm(spec: ModelSpec) -> LLM:
    # Set environment variable for Ollama
    import os
    if spec.base_url:
        os.environ["OLLAMA_API_BASE"] = spec.base_url
    
    kwargs: dict[str, Any] = {
        "model": spec.litellm_model,
        "base_url": spec.base_url,
        "api_base": spec.base_url,  # Explicitly set api_base for LiteLLM
        "stream": False,
        "temperature": spec.temperature,
        "top_p": spec.top_p,
    }
    if spec.seed is not None:
        kwargs["seed"] = spec.seed
    if spec.max_tokens is not None:
        kwargs["max_tokens"] = spec.max_tokens
    # num_ctx is deliberately NOT passed here: the OpenAI-compatible client
    # rejects it. It is baked into the served model tag instead — see
    # ollama_models.ensure_context_model and Pipeline._resolve_models.
    return LLM(**kwargs)


def _usage(result: Any) -> tuple[int, int]:
    usage = getattr(result, "token_usage", None)
    if usage is None:
        return 0, 0
    return (
        int(getattr(usage, "prompt_tokens", 0) or 0),
        int(getattr(usage, "completion_tokens", 0) or 0),
    )


def _run_single(agent: Agent, description: str, expected_output: str) -> tuple[str, int, int]:
    """Run one agent on one task and return (raw output, prompt tok, completion tok)."""
    task = Task(description=description, agent=agent, expected_output=expected_output)
    crew = Crew(agents=[agent], tasks=[task], verbose=False)
    result = crew.kickoff()
    raw = result.tasks_output[0].raw if result.tasks_output else ""
    p, c = _usage(result)
    return raw or "", p, c


class Pipeline:
    """Executes the nine-task lifecycle for one (config, case study, seed)."""

    def __init__(
        self,
        config: RunConfig,
        case_study: CaseStudy,
        seed: int,
        out_dir: pathlib.Path,
        log: Callable[[str], None] = print,
        controller: Any | None = None,
    ) -> None:
        self.config = config
        self.case_study = case_study
        self.seed = seed
        self.out_dir = out_dir
        self.log = log
        self.controller = controller
        self.artifacts: dict[str, str] = {}
        self.results: dict[str, TaskResult] = {}
        self._llm_cache: dict[str, LLM] = {}

        # Pick the right task registry based on the config's task_set.
        if config.task_set == "six_step":
            self.task_order = SIX_STEP_ORDER
            self.tasks_map = SIX_STEP_TASKS
        else:
            self.task_order = TASK_ORDER
            self.tasks_map = TASKS

        self.out_dir.mkdir(parents=True, exist_ok=True)
        (self.out_dir / "artifacts").mkdir(exist_ok=True)
        self.model_notes = self._resolve_models()
        
        # Initialize orchestrator if enabled
        self.orchestrator = None
        if config.orchestrator_mode and config.controller:
            from .orchestrator import Orchestrator
            self.orchestrator = Orchestrator(
                spec=config.controller,
                case_study=case_study,
                task_order=self.task_order,
                tasks_map=self.tasks_map,
                seed=seed,
                policy=config.orchestrator_policy,
                log=self.log
            )

    def _resolve_models(self) -> dict[str, str]:
        """Bake each task's requested num_ctx into a pinned Ollama model tag.

        Done once per run, before any generation, so every task in the run uses
        a model whose context window is an explicit part of its identity.
        """
        notes: dict[str, str] = {}
        resolved: dict[str, ModelSpec] = {}
        for task_id, spec in self.config.models.items():
            if spec.provider != "ollama" or not spec.num_ctx:
                resolved[task_id] = spec
                continue
            tag, note = ensure_context_model(spec.model, spec.num_ctx)
            resolved[task_id] = dataclasses.replace(spec, model=tag)
            if note not in notes.values():
                notes[tag] = note
                self.log(f"model: {note}")
        # RunConfig is frozen; swap in the resolved map for this run only.
        object.__setattr__(self.config, "models", resolved)
        return notes

    # -- model / agent construction -------------------------------------------------

    def _llm_for(self, spec: ModelSpec) -> LLM:
        keyed = spec.with_seed(self.seed)
        key = json.dumps(dataclasses.asdict(keyed), sort_keys=True)
        if key not in self._llm_cache:
            self._llm_cache[key] = _build_llm(keyed)
        return self._llm_cache[key]

    def _producer(self, spec: TaskSpec) -> Agent:
        return Agent(
            name=f"{spec.name} Producer",
            role=spec.producer_role,
            goal=spec.producer_goal,
            backstory=spec.producer_backstory,
            llm=self._llm_for(self.config.model_for(spec.task_id)),
            verbose=False,
        )

    def _reviewer(self, spec: TaskSpec) -> Agent:
        # Producer and reviewer share the model within a task — the fairness
        # constraint that makes C1/C2/C3 differ only in task-level assignment.
        return Agent(
            name=f"{spec.name} Reviewer",
            role=spec.reviewer_role,
            goal=spec.reviewer_goal,
            backstory=spec.reviewer_backstory,
            llm=self._llm_for(self.config.model_for(spec.task_id)),
            verbose=False,
        )

    # -- prompt assembly ------------------------------------------------------------

    def _upstream_block(self, spec: TaskSpec) -> str:
        """Render the approved upstream artifacts this task depends on."""
        limit = self.config.upstream_char_limit
        chunks: list[str] = []
        for dep in spec.upstream:
            artifact = self.artifacts.get(dep, "")
            if not artifact:
                continue
            dep_name = self.tasks_map[dep].name
            body = artifact if limit is None else artifact[:limit]
            if limit is not None and len(artifact) > limit:
                body += "\n...[truncated]"
            chunks.append(f"### Upstream artifact — {dep} {dep_name}\n{body}\n")
        return "\n".join(chunks)

    def _producer_prompt(self, spec: TaskSpec, feedback: str) -> str:
        instructions = spec.instructions.format(
            system_description=self.case_study.system_description.strip(),
            java_package=self.case_study.ground_truth.get("java_package", "app"),
        )
        parts = [instructions]
        upstream = self._upstream_block(spec)
        if upstream:
            parts.append(upstream)
        if feedback:
            parts.append(f"### Reviewer Feedback to Address\n{feedback.strip()}\n")
        parts.append(
            "Begin your answer directly with the artifact. Do not include commentary, "
            "'Thought:', or reasoning."
        )
        return "\n\n".join(parts)

    # -- the loop -------------------------------------------------------------------

    def run_task(self, task_id: str) -> TaskResult:
        spec = self.tasks_map[task_id]
        model_name = self.config.model_for(task_id).litellm_model
        self.log(f"\n=== {task_id} {spec.name}  [model: {model_name}] ===")

        producer = self._producer(spec)
        reviewer = self._reviewer(spec)

        feedback = ""
        approved = False
        final: str | None = None
        attempts: list[Attempt] = []
        reviews: list[ReviewRound] = []
        best_valid: str = ""          # longest artifact that passed the shape gate
        last_attempt: str = ""        # most recent output, valid or not
        t_task = time.time()
        iterations_used = 0

        for iteration in range(1, self.config.max_iterations + 1):
            iterations_used = iteration
            candidate = ""
            for retry in range(1, self.config.max_retries + 1):
                prompt = self._producer_prompt(spec, feedback)
                t0 = time.time()
                try:
                    raw, ptok, ctok = _run_single(producer, prompt, spec.expected_output)
                    err = None
                except Exception as exc:  # a served model can fail mid-run
                    raw, ptok, ctok = "", 0, 0
                    err = friendly_llm_error(exc, self.config.model_for(task_id))
                    self.log(f"  ! producer error: {err}")
                    traceback.print_exc()
                elapsed = time.time() - t0

                candidate = strip_thought_block(raw)
                ok = spec.validator(raw)
                attempts.append(
                    Attempt(iteration, retry, ok, len(candidate), elapsed, ptok, ctok, err)
                )
                self.log(
                    f"  iter {iteration} try {retry}: {'valid' if ok else 'INVALID'} "
                    f"({len(candidate)} chars, {elapsed:.1f}s)"
                )
                if candidate:
                    last_attempt = candidate
                if ok:
                    if len(candidate) > len(best_valid):
                        best_valid = candidate
                    break
                feedback = (
                    f"The previous output was not a usable {spec.name} artifact. "
                    f"{spec.review_reject_hint.replace('REJECTED: ', '')}"
                )

            if not spec.validator(candidate):
                self.log(f"  no valid {task_id} output this round; retrying review round")
                continue

            # ---- review ----
            t0 = time.time()
            try:
                verdict_raw, ptok, ctok = _run_single(
                    reviewer,
                    review_prompt(spec, candidate),
                    "Either 'APPROVED' or 'REJECTED: [specific feedback]'",
                )
            except Exception as exc:
                self.log(f"  ! reviewer error: {friendly_llm_error(exc, self.config.model_for(task_id))}")
                verdict_raw, ptok, ctok = "", 0, 0
            elapsed = time.time() - t0
            verdict = strip_thought_block(verdict_raw)
            is_approved = reviewer_approved(verdict_raw)
            reviews.append(
                ReviewRound(iteration, is_approved, verdict[:2000], elapsed, ptok, ctok)
            )
            self.log(f"  review {iteration}: {'APPROVED' if is_approved else 'REJECTED'}")

            if is_approved:
                final = candidate
                approved = True
                break
            feedback = reviewer_feedback(verdict_raw) or "No review output provided."

        fallback_used = False
        if final is None:
            # Baseline fallback: keep the best rejected artifact rather than nothing,
            # so downstream tasks still receive an input (and the run stays scorable).
            final = best_valid or last_attempt or ""
            fallback_used = bool(final)
            self.log(
                "  ⚠ no approval within N iterations; "
                f"{'using best rejected artifact' if fallback_used else 'no artifact produced'}"
            )

        # Controller hook (Configuration 3 only; None for C1/C2).
        if self.controller is not None:
            revised = self.controller.on_artifact(
                task_id=task_id, artifact=final, artifacts=self.artifacts, pipeline=self
            )
            if revised is not None:
                final = revised

        result = TaskResult(
            task_id=task_id,
            name=spec.name,
            model=model_name,
            artifact=final,
            approved=approved,
            fallback_used=fallback_used,
            iterations_used=iterations_used,
            attempts=attempts,
            reviews=reviews,
            seconds=time.time() - t_task,
        )
        self.artifacts[task_id] = final
        self.results[task_id] = result
        (self.out_dir / "artifacts" / spec.artifact_filename).write_text(final)
        self._write_trace()
        return result

    def revise_artifact(self, task_id: str, current: str, feedback: str) -> str:
        """Re-run a task's producer with external feedback (used by the controller).

        The revision is produced by the task's OWN producer model, so a C3
        improvement is attributable to the controller's mediation rather than to
        the controller model writing the artifact itself. Attempts are appended to
        the task's record so the extra cost of C3 stays visible.
        """
        spec = self.tasks_map[task_id]
        producer = self._producer(spec)
        prompt = self._producer_prompt(spec, feedback)
        prompt += (
            "\n\n### Current artifact to correct\n"
            f"{current[:8000]}\n\n"
            "Return the complete corrected artifact, not a diff or commentary."
        )
        t0 = time.time()
        try:
            raw, ptok, ctok = _run_single(producer, prompt, spec.expected_output)
            err = None
        except Exception as exc:
            raw, ptok, ctok, err = "", 0, 0, f"{type(exc).__name__}: {exc}"
            self.log(f"  ! controller revision error: {err}")
        candidate = strip_thought_block(raw)
        ok = spec.validator(raw)

        result = self.results.get(task_id)
        if result is not None:
            result.attempts.append(
                Attempt(0, 0, ok, len(candidate), time.time() - t0, ptok, ctok, err)
            )
        if not ok or not candidate:
            return current
        return candidate

    def adopt_completed(self, prior_run_dir: pathlib.Path) -> list[str]:
        """Load already-finished tasks from an interrupted run so they are not redone.

        A long C3 run can be killed by memory pressure after most tasks have
        finished; artifacts and ``trace.json`` are written incrementally after
        every task, so the completed prefix is recoverable. Only tasks that have
        BOTH a non-empty artifact file and a trace record are adopted, and they
        are adopted strictly as an unbroken prefix of ``TASK_ORDER`` — a task is
        never resumed on top of a missing dependency, which would silently
        change its prompt and void comparability.

        Returns the task ids adopted.
        """
        trace_path = prior_run_dir / "trace.json"
        if not trace_path.exists():
            return []
        prior = json.loads(trace_path.read_text())
        if prior.get("config_fingerprint") != self.config.fingerprint():
            raise ValueError(
                "refusing to resume: prior run's config fingerprint "
                f"{prior.get('config_fingerprint')!r} != current "
                f"{self.config.fingerprint()!r}"
            )
        if prior.get("case_study") != self.case_study.key or prior.get("seed") != self.seed:
            raise ValueError("refusing to resume: case study or seed differs")

        records = {r["task_id"]: r for r in prior.get("tasks", [])}
        adopted: list[str] = []
        for task_id in self.task_order:
            spec = self.tasks_map[task_id]
            src = prior_run_dir / "artifacts" / spec.artifact_filename
            record = records.get(task_id)
            if record is None or not src.exists():
                break
            body = src.read_text()
            if not body.strip():
                break
            self.artifacts[task_id] = body
            self.results[task_id] = TaskResult.from_dict(record, body)
            (self.out_dir / "artifacts" / spec.artifact_filename).write_text(body)
            adopted.append(task_id)

        if adopted:
            self._write_trace()
            self.log(f"resumed {len(adopted)} completed task(s) from {prior_run_dir.name}: "
                     f"{', '.join(adopted)}")
        return adopted

    def run(self) -> dict[str, TaskResult]:
        # Orchestrator mode: delegate to orchestrator
        if self.orchestrator:
            self.log("\n🎯 Running in ORCHESTRATOR mode\n")
            system_desc = self.case_study.system_description
            report = self.orchestrator.orchestrate(system_desc, self)
            
            # Write orchestrator report
            report_path = self.out_dir / "orchestrator_report.json"
            self.orchestrator.write_report(report_path)
            
            # Artifacts already populated by orchestrator via run_single_task()
            # Continue with normal trace writing
            self._write_trace()
            return self.results
        
        # Sequential pipeline mode (original behavior)
        for task_id in self.task_order:
            if task_id in self.results:
                self.log(f"\n=== {task_id} {self.tasks_map[task_id].name}  [resumed, not re-run] ===")
                continue
            self.run_task(task_id)
        return self.results
    
    def run_single_task(
        self, 
        task_id: str, 
        upstream_artifacts: dict[str, str]
    ) -> TaskResult:
        """Run a single task with given upstream artifacts.
        
        Used by Orchestrator for delegation. Temporarily sets artifacts,
        runs the task, then returns the result.
        
        Args:
            task_id: Task to run (e.g., "T1")
            upstream_artifacts: Already-completed artifacts from earlier phases
            
        Returns:
            TaskResult with the produced artifact
        """
        # Temporarily populate artifacts dict
        original_artifacts = self.artifacts.copy()
        self.artifacts.update(upstream_artifacts)
        
        try:
            # Run the task normally
            result = self.run_task(task_id)
            return result
        finally:
            # Restore original state (though orchestrator will manage artifacts)
            pass  # Orchestrator manages the artifacts dict

    # -- persistence ----------------------------------------------------------------

    def _write_trace(self) -> None:
        trace = {
            "config": self.config.name,
            "config_fingerprint": self.config.fingerprint(),
            "case_study": self.case_study.key,
            "seed": self.seed,
            "task_set": self.config.task_set,
            "models": {
                t: self.config.model_for(t).litellm_model for t in self.task_order
            },
            "model_notes": self.model_notes,
            "max_iterations": self.config.max_iterations,
            "max_retries": self.config.max_retries,
            "tasks": [self.results[t].to_dict() for t in self.task_order if t in self.results],
        }
        (self.out_dir / "trace.json").write_text(json.dumps(trace, indent=2))
