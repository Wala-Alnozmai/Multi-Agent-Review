"""Final-output evaluation: completeness and consistency.

The baseline paper scores *intermediate* artifacts with
V = 1 - (I_struct + I_sem)/I. This study's primary target is the **final output**
judged against the original requirements using Completeness and Consistency.
Both are computed here: the baseline validity score per task is kept for
comparability, and the final-output metrics are the primary outcome.

Each metric can combine a deterministic signal (symbol presence, traceability)
with an optional LLM-judge signal. The judge model is fixed across
configurations so the instrument is not itself a variable.
"""

from __future__ import annotations

import dataclasses
import json
import pathlib
import re
from typing import Any

from crewai import Agent, Crew, Task
from crewai.llm import LLM

from .config import CaseStudy, ModelSpec, RunConfig, friendly_llm_error
from .javabuild import BuildReport, extract_java
from .ollama_models import ensure_context_model
from .tasks import TASK_ORDER, TASKS, SIX_STEP_TASKS, SIX_STEP_ORDER

YES = re.compile(r"\b(yes|true|satisfied|implemented|present)\b", re.I)
NO = re.compile(r"\b(no|false|absent|missing|not implemented)\b", re.I)


# --------------------------------------------------------------------------- judge


class Judge:
    """A fixed LLM used only for semantic yes/no checks against the final code."""

    def __init__(self, spec: ModelSpec, seed: int) -> None:
        # Same context-pinning path as the pipeline: num_ctx cannot be sent per
        # request, so it must live in the served model tag.
        if spec.provider == "ollama" and spec.num_ctx:
            tag, _ = ensure_context_model(spec.model, spec.num_ctx)
            spec = dataclasses.replace(spec, model=tag)
        self.spec = spec.with_seed(seed)
        self.llm = LLM(
            model=self.spec.litellm_model,
            base_url=self.spec.base_url,
            stream=False,
            temperature=0.0,
            top_p=1.0,
            seed=seed,
        )
        self.agent = Agent(
            name="Evaluation Judge",
            role="Software Evaluation Judge",
            goal=(
                "Decide, strictly from the code shown, whether a stated property holds. "
                "Answer only VERDICT: YES or VERDICT: NO with one short reason."
            ),
            backstory=(
                "A rigorous code auditor who never assumes unseen behavior and answers "
                "only from the evidence in the provided source."
            ),
            llm=self.llm,
            verbose=False,
        )
        self.calls: list[dict[str, Any]] = []

    def ask(self, question: str, code: str, label: str) -> tuple[bool, str]:
        prompt = (
            "You are auditing a generated Java system. Answer ONLY from the code below.\n"
            "Do not assume behavior that is not visible in the code.\n\n"
            f"### Question\n{question}\n\n"
            f"### Java source\n```java\n{code[:40000]}\n```\n\n"
            "Answer in exactly this form:\n"
            "VERDICT: YES or VERDICT: NO\n"
            "REASON: <one sentence citing the class or method>"
        )
        task = Task(
            description=prompt,
            agent=self.agent,
            expected_output="VERDICT: YES|NO followed by REASON: <one sentence>",
        )
        try:
            result = Crew(agents=[self.agent], tasks=[task], verbose=False).kickoff()
            raw = result.tasks_output[0].raw if result.tasks_output else ""
        except Exception as exc:
            raw = f"VERDICT: NO\nREASON: judge error {friendly_llm_error(exc, self.spec)}"
        verdict = _parse_verdict(raw)
        self.calls.append({"label": label, "question": question, "raw": raw[:800],
                           "verdict": verdict})
        return verdict, raw[:800]


def _parse_verdict(raw: str) -> bool:
    m = re.search(r"VERDICT:\s*(YES|NO)", raw or "", re.I)
    if m:
        return m.group(1).upper() == "YES"
    head = (raw or "")[:120]
    if YES.search(head) and not NO.search(head):
        return True
    return False


# ----------------------------------------------------------------- deterministic


def _symbol_present(code: str, groups: list[list[str]]) -> bool:
    """A requirement's symbol evidence: every group needs one matching token."""
    low = code.lower()
    for group in groups:
        if not any(tok.lower() in low for tok in group):
            return False
    return bool(groups)


def _name_present(code: str, names: list[str]) -> bool:
    low = code.lower()
    return any(n.lower() in low for n in names)


# ------------------------------------------------------------------- the metrics


@dataclasses.dataclass
class ItemScore:
    id: str
    text: str
    symbol_hit: bool
    judge_hit: bool
    score: float
    evidence: str = ""


@dataclasses.dataclass
class Evaluation:
    case_study: str
    config: str
    seed: int

    completeness: float
    consistency: float

    completeness_items: list[ItemScore] = dataclasses.field(default_factory=list)
    consistency_detail: dict[str, Any] = dataclasses.field(default_factory=dict)

    task_validity: dict[str, float] = dataclasses.field(default_factory=dict)
    build: dict[str, Any] = dataclasses.field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return dataclasses.asdict(self)


def _final_code(artifacts: dict[str, str], package: str, impl_task: str = "T8") -> str:
    """Concatenated production source — the object under evaluation."""
    files = extract_java(artifacts.get(impl_task, ""), package)
    return "\n\n".join(f.source for f in files if not f.is_test)


def evaluate_completeness(
    case: CaseStudy, code: str, judge: Judge | None
) -> tuple[float, list[ItemScore]]:
    """Fraction of ground-truth requirements implemented in the final code.

    With a judge, a requirement scores 1.0 only when symbol evidence and the
    judge agree, and 0.5 when just one does, so partial implementations stay
    visible. Without a judge the half-credit rule would cap every requirement
    at 0.5 and the metric would top out at 0.500 regardless of the code, so
    scoring falls back to strict binary on the symbol evidence alone.
    """
    items: list[ItemScore] = []
    for req in case.requirements:
        sym = _symbol_present(code, req.get("symbols", []))
        if judge is None or not code:
            jhit, evidence = False, ""
            score = 1.0 if sym else 0.0
        else:
            jhit, evidence = judge.ask(req["judge"], code, f"completeness:{req['id']}")
            score = 1.0 if (sym and jhit) else (0.5 if (sym or jhit) else 0.0)
        items.append(ItemScore(req["id"], req["text"], sym, jhit, score, evidence))
    total = sum(i.score for i in items)
    return (total / len(items) if items else 0.0), items


def evaluate_consistency(
    case: CaseStudy, artifacts: dict[str, str], code: str
) -> tuple[float, dict[str, Any]]:
    """Agreement between requirements, design artifacts, and the final code.

    Three deterministic traces are averaged:
      - concept trace: T4 domain concepts that survive into the code
      - operation trace: T5 system operations that appear as methods in the code
      - design trace: T7 design-class-diagram classes present in the code
    A design element promised upstream and missing downstream is an
    inconsistency, which is exactly what the controller in C3 is meant to catch.
    """
    detail: dict[str, Any] = {}

    concepts = case.concepts
    concept_hits = [c for c in concepts if _name_present(code, [c["name"], *c.get("aliases", [])])]
    concept_score = len(concept_hits) / len(concepts) if concepts else 0.0
    detail["concepts_total"] = len(concepts)
    detail["concepts_in_code"] = [c["name"] for c in concept_hits]
    detail["concepts_missing"] = [
        c["name"] for c in concepts if c not in concept_hits
    ]

    ops = case.operations
    op_hits = [o for o in ops if _name_present(code, [o["name"], *o.get("aliases", [])])]
    op_score = len(op_hits) / len(ops) if ops else 0.0
    detail["operations_total"] = len(ops)
    detail["operations_in_code"] = [o["name"] for o in op_hits]
    detail["operations_missing"] = [o["name"] for o in ops if o not in op_hits]

    design = artifacts.get("T7", artifacts.get("T4", ""))  # T7 nine-step, T4 six-step
    design_classes = sorted(set(re.findall(r"\bclass\s+([A-Z][A-Za-z0-9_]*)", design)))
    if design_classes:
        present = [c for c in design_classes if re.search(rf"\b{re.escape(c)}\b", code)]
        design_score = len(present) / len(design_classes)
    else:
        present, design_score = [], 0.0
    detail["design_classes_total"] = len(design_classes)
    detail["design_classes_in_code"] = present
    detail["design_classes_missing"] = [c for c in design_classes if c not in present]

    detail["concept_trace"] = round(concept_score, 4)
    detail["operation_trace"] = round(op_score, 4)
    detail["design_trace"] = round(design_score, 4)

    parts = [concept_score, op_score]
    if design_classes:
        parts.append(design_score)
    return (sum(parts) / len(parts)), detail


def baseline_task_validity(trace: dict[str, Any]) -> dict[str, float]:
    """V = 1 - (I_struct + I_sem)/I per task, in the baseline's spirit.

    The baseline counts violating elements by hand. Here the two observable
    proxies are used: whether the artifact passed the structural gate (I_struct)
    and whether the reviewer approved it on semantic grounds (I_sem), averaged
    per task. This is reported for comparability with the baseline's tables,
    not as the primary outcome.
    """
    out: dict[str, float] = {}
    for task in trace.get("tasks", []):
        attempts = task.get("attempts", [])
        struct_ok = any(a["valid"] for a in attempts)
        sem_ok = task.get("approved", False)
        out[task["task_id"]] = round((int(struct_ok) + int(sem_ok)) / 2.0, 4)
    return out


def evaluate_run(
    run_dir: pathlib.Path,
    config: RunConfig,
    case: CaseStudy,
    seed: int,
    build: BuildReport | None = None,
    use_judge: bool = True,
) -> Evaluation:
    """Score one completed run directory and write evaluation.json beside it."""
    # Pick the right task registry for this config.
    if config.task_set == "six_step":
        task_order = SIX_STEP_ORDER
        tasks_map = SIX_STEP_TASKS
        impl_task = "T5"   # Java Implementation in six-step
        test_task = "T6"   # JUnit Testing in six-step
    else:
        task_order = TASK_ORDER
        tasks_map = TASKS
        impl_task = "T8"
        test_task = "T9"

    artifacts = {}
    for task_id in task_order:
        path = run_dir / "artifacts" / tasks_map[task_id].artifact_filename
        artifacts[task_id] = path.read_text() if path.exists() else ""

    package = case.ground_truth.get("java_package", "app")
    code = _final_code(artifacts, package, impl_task)

    judge = Judge(config.judge, seed) if (use_judge and config.judge) else None

    completeness, comp_items = evaluate_completeness(case, code, judge)
    consistency, cons_detail = evaluate_consistency(case, artifacts, code)

    trace_path = run_dir / "trace.json"
    trace = json.loads(trace_path.read_text()) if trace_path.exists() else {}

    ev = Evaluation(
        case_study=case.key,
        config=config.name,
        seed=seed,
        completeness=round(completeness, 4),
        consistency=round(consistency, 4),
        completeness_items=comp_items,
        consistency_detail=cons_detail,
        task_validity=baseline_task_validity(trace),
        build=build.to_dict() if build is not None else {},
    )
    (run_dir / "evaluation.json").write_text(json.dumps(ev.to_dict(), indent=2))
    judge_path = run_dir / "judge_calls.json"
    if judge is not None:
        judge_path.write_text(json.dumps(judge.calls, indent=2))
    elif judge_path.exists():
        # A judge-free re-score must not leave an earlier run's judge audit
        # behind, or the directory would document checks this scoring never made.
        judge_path.unlink()
    return ev
