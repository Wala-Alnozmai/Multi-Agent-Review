"""The Configuration 3 controller agent.

C3 differs from C2 by exactly one thing: this object. It is attached to the
pipeline after each task completes and decides whether the artifact may advance.

Design constraints that keep the C2-vs-C3 comparison honest:

* **The controller never writes artifacts.** It inspects, complains, and forces
  the *producer* to revise. If it authored content, any C3 improvement could be
  attributed to a ninth (and larger) model quietly doing the work rather than to
  mediation, and the comparison would be meaningless.
* **Deterministic checks come first.** Traceability and schema violations are
  computed from the artifacts themselves, not asked of a model. The controller
  LLM is consulted only for cross-phase semantic agreement, which cannot be
  computed syntactically.
* **Every intervention is recorded.** The ledger written to disk lets a reader
  see exactly what the controller detected, what it demanded, and whether the
  revision actually fixed it — so "the controller helped" is auditable rather
  than asserted.

The controller's own revision rounds are bounded by ``max_consistency_rounds``
and are reported separately from the producer/reviewer iterations, so C3's extra
cost is visible rather than hidden inside the same counter.
"""

from __future__ import annotations

import dataclasses
import json
import re
from typing import Any

from crewai import Agent, Crew, Task
from crewai.llm import LLM

from .config import CaseStudy, ModelSpec, friendly_llm_error
from .ollama_models import ensure_context_model
from .tasks import TASKS, SIX_STEP_TASKS
from .validators import strip_thought_block

# Artifacts whose upstream elements must survive into them, and the regex that
# names an element in the upstream artifact.
ID_PATTERNS = {
    "T1": re.compile(r"\b((?:FR|NFR)\d+)\b"),
    "T2": re.compile(r"\b(UC\d+)\b"),
    "T3": re.compile(r"\b(UC\d+)\b"),
}


@dataclasses.dataclass
class LedgerEntry:
    """One controller decision on one artifact."""

    task_id: str
    round_index: int
    passed: bool
    findings: list[str]
    deterministic_findings: list[str]
    semantic_findings: list[str]
    revised: bool
    seconds: float

    def to_dict(self) -> dict[str, Any]:
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "LedgerEntry":
        return cls(
            task_id=d["task_id"],
            round_index=d["round_index"],
            passed=d["passed"],
            findings=list(d.get("findings", [])),
            deterministic_findings=list(d.get("deterministic_findings", [])),
            semantic_findings=list(d.get("semantic_findings", [])),
            revised=d["revised"],
            seconds=d["seconds"],
        )


class Controller:
    """Artifact ledger plus cross-phase consistency gate (Configuration 3 only)."""

    def __init__(
        self,
        spec: ModelSpec,
        case_study: CaseStudy,
        seed: int,
        policy: dict[str, Any] | None = None,
        log=print,
        tasks_map: dict[str, Any] | None = None,
    ) -> None:
        self.spec = spec.with_seed(seed)
        self.case = case_study
        self.log = log
        # Use the caller-supplied task registry so the controller validates
        # against the same task specs the pipeline is actually executing.
        # Falls back to the 9-step TASKS for backward compatibility.
        self.tasks_map: dict[str, Any] = tasks_map if tasks_map is not None else TASKS
        policy = policy or {}
        self.max_rounds = int(policy.get("max_consistency_rounds", 2))
        self.checks = set(policy.get("checks", ["traceability", "schema", "cross_phase"]))
        self.ledger: list[LedgerEntry] = []

        from .native_llm import OllamaNativeLLM
        self.llm = OllamaNativeLLM(
            model=self.spec.model,
            base_url=self.spec.base_url.rstrip("/"),
            temperature=0.0,
            top_p=1.0,
            seed=seed,
            # Configured limits, as applied by the Hermes version.
            max_tokens=self.spec.max_tokens,
            num_ctx=self.spec.num_ctx,
        )
        self.agent = Agent(
            name="Consistency Controller",
            role="Cross-Phase Consistency Controller",
            goal=(
                "Detect contradictions between a newly produced artifact and the "
                "artifacts approved before it. Report only concrete, actionable "
                "inconsistencies; never rewrite the artifact yourself."
            ),
            backstory=(
                "An exacting systems architect who mediates between specialists that "
                "do not share assumptions, and who insists every design element "
                "introduced upstream is honoured downstream."
            ),
            llm=self.llm,
            verbose=False,
            max_retry_limit=0,
        )

    # ---------------------------------------------------------------- checks

    def _traceability_findings(self, task_id: str, artifact: str,
                               artifacts: dict[str, str]) -> list[str]:
        """Upstream identifiers that vanished downstream, computed exactly."""
        findings: list[str] = []
        spec = self.tasks_map[task_id]
        for dep in spec.upstream:
            pattern = ID_PATTERNS.get(dep)
            if pattern is None:
                continue
            upstream_ids = set(pattern.findall(artifacts.get(dep, "")))
            if not upstream_ids:
                continue
            present = {i for i in upstream_ids if re.search(rf"\b{i}\b", artifact)}
            missing = sorted(upstream_ids - present)
            if missing:
                findings.append(
                    f"{len(missing)} element(s) from {dep} are absent here: "
                    f"{', '.join(missing[:12])}"
                    + (" …" if len(missing) > 12 else "")
                )
        return findings

    def _is_code_task(self, task_id: str) -> bool:
        """Whether this task produces Java source (implementation or tests).

        Derived from the task spec name so the check works for both the
        nine-step pipeline (T8/T9) and the six-step pipeline (T5/T6).
        """
        spec = self.tasks_map.get(task_id)
        if not spec:
            return False
        name_lower = spec.name.lower()
        return ("implementation" in name_lower or "java" in name_lower
                or "junit" in name_lower or "testing" in name_lower)

    def _is_impl_task(self, task_id: str) -> bool:
        """Whether this is the main Java implementation task (not the test task)."""
        spec = self.tasks_map.get(task_id)
        if not spec:
            return False
        name_lower = spec.name.lower()
        return ("implementation" in name_lower
                or ("java" in name_lower and "test" not in name_lower
                    and "junit" not in name_lower))

    def _schema_findings(self, task_id: str, artifact: str) -> list[str]:
        """Structural requirements the artifact must keep to be usable downstream."""
        findings: list[str] = []
        task_spec = self.tasks_map[task_id]
        if not task_spec.validator(artifact):
            findings.append(
                "The artifact does not satisfy the structural requirements for "
                f"{task_spec.name}."
            )
        if self._is_code_task(task_id):
            if "```" not in artifact:
                findings.append("Code is not emitted inside fenced java code blocks.")
            if "// File:" not in artifact:
                findings.append(
                    "Code blocks lack the required `// File: <Name>.java` headers."
                )
            for placeholder in ("// Implementation", "// implementation", "TODO"):
                if placeholder in artifact:
                    findings.append(
                        f"Method bodies are left unimplemented (found '{placeholder}'). "
                        "Every method must contain working logic."
                    )
                    break
        if self._is_impl_task(task_id) and "import " not in artifact:
            findings.append(
                "No import statements are present; collection and utility types "
                "used in the code will not resolve."
            )
        return findings

    def _semantic_findings(self, task_id: str, artifact: str,
                           artifacts: dict[str, str]) -> list[str]:
        """Cross-phase agreement, the one check that needs a model."""
        spec = self.tasks_map[task_id]
        if not spec.upstream:
            return []
        context = "\n\n".join(
            f"### {dep} {self.tasks_map[dep].name}\n{artifacts.get(dep, '')[:6000]}"
            for dep in spec.upstream if artifacts.get(dep)
        )
        if not context:
            return []
        prompt = (
            "You are checking one software artifact against the artifacts approved "
            "before it. Report ONLY contradictions: elements the upstream artifacts "
            "specify that this artifact contradicts, renames, or silently drops.\n\n"
            f"{context}\n\n"
            f"### Newly produced {spec.name}\n{artifact[:8000]}\n\n"
            "If the new artifact is consistent with everything above, reply with "
            "exactly: CONSISTENT\n"
            "Otherwise reply with up to three lines, each starting 'INCONSISTENT: ' "
            "and naming the specific element and the contradiction. Do not rewrite "
            "the artifact and do not suggest general improvements."
        )
        task = Task(
            description=prompt,
            agent=self.agent,
            expected_output="CONSISTENT, or up to three 'INCONSISTENT: ...' lines",
        )
        try:
            from .call_audit import audit_context
            with audit_context(task_id, "controller"):
                result = Crew(agents=[self.agent], tasks=[task], verbose=False).kickoff()
            raw = strip_thought_block(
                result.tasks_output[0].raw if result.tasks_output else ""
            )
        except Exception as exc:
            self.log(f"  controller: semantic check failed ({friendly_llm_error(exc, self.spec)}); skipping")
            return []
        if not raw or "CONSISTENT" in raw.upper().split("INCONSISTENT")[0][:40]:
            return []
        return [
            line.split("INCONSISTENT:", 1)[1].strip()
            for line in raw.splitlines()
            if "INCONSISTENT:" in line.upper()
        ][:3]

    # ------------------------------------------------------------ entry point

    def on_artifact(self, task_id: str, artifact: str, artifacts: dict[str, str],
                    pipeline) -> str | None:
        """Gate one artifact. Returns a replacement artifact, or None to keep it.

        Any replacement is produced by re-running the task's own producer with the
        controller's complaint as feedback — the controller itself never authors
        artifact content.
        """
        import time

        current = artifact
        for round_index in range(1, self.max_rounds + 1):
            t0 = time.time()
            deterministic: list[str] = []
            if "traceability" in self.checks:
                deterministic += self._traceability_findings(task_id, current, artifacts)
            if "schema" in self.checks:
                deterministic += self._schema_findings(task_id, current)
            semantic: list[str] = []
            if "cross_phase" in self.checks and current:
                semantic = self._semantic_findings(task_id, current, artifacts)

            findings = deterministic + semantic
            if not findings:
                self.ledger.append(LedgerEntry(
                    task_id, round_index, True, [], deterministic, semantic,
                    False, time.time() - t0,
                ))
                self.log(f"  controller: {task_id} consistent")
                return None if current == artifact else current

            self.log(f"  controller: {task_id} round {round_index} — "
                     f"{len(findings)} finding(s), requesting revision")
            for f in findings[:4]:
                self.log(f"    · {f[:150]}")

            feedback = (
                "A cross-phase consistency check found the following problems. "
                "Fix every one of them and return the complete corrected artifact:\n"
                + "\n".join(f"- {f}" for f in findings)
            )
            revised = pipeline.revise_artifact(task_id, current, feedback)
            improved = bool(revised) and revised != current
            self.ledger.append(LedgerEntry(
                task_id, round_index, False, findings, deterministic, semantic,
                improved, time.time() - t0,
            ))
            if not improved:
                self.log(f"  controller: {task_id} revision produced no change; accepting")
                return None if current == artifact else current
            current = revised

        return None if current == artifact else current

    def adopt_ledger(self, prior_ledger_path, task_ids: list[str]) -> int:
        """Carry forward prior controller entries for resumed tasks.

        Without this, resuming would report zero interventions for tasks that
        were in fact gated and revised in the killed run, understating C3's work.
        Only entries for ``task_ids`` are adopted.
        """
        if not prior_ledger_path.exists() or not task_ids:
            return 0
        payload = json.loads(prior_ledger_path.read_text())
        wanted = set(task_ids)
        adopted = [
            LedgerEntry.from_dict(e)
            for e in payload.get("interventions", [])
            if e.get("task_id") in wanted
        ]
        self.ledger = adopted + self.ledger
        return len(adopted)

    def write_ledger(self, path) -> None:
        payload = {
            "controller_model": self.spec.litellm_model,
            "max_consistency_rounds": self.max_rounds,
            "checks": sorted(self.checks),
            "interventions": [e.to_dict() for e in self.ledger],
            "summary": {
                "tasks_gated": len({e.task_id for e in self.ledger}),
                "tasks_passed_first_check": len(
                    {e.task_id for e in self.ledger if e.passed and e.round_index == 1}
                ),
                "revisions_forced": sum(1 for e in self.ledger if e.revised),
                "total_findings": sum(len(e.findings) for e in self.ledger),
            },
        }
        path.write_text(json.dumps(payload, indent=2))
