"""Offline tests for everything that does not need a model.

Run: python -m pytest pipeline/tests -q
"""

from __future__ import annotations

import json
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from maspipe import cli, javabuild, report, validators  # noqa: E402
from maspipe.config import (  # noqa: E402
    available_case_studies,
    available_configs,
    load_case_study,
    load_config,
)
from maspipe.evaluate import (  # noqa: E402
    Evaluation,
    baseline_task_validity,
    evaluate_completeness,
    evaluate_consistency,
)
from maspipe.tasks import SIX_STEP_ORDER, SIX_STEP_TASKS, TASK_ORDER, TASKS  # noqa: E402


# ------------------------------------------------------------------ config


def test_c1_is_homogeneous_across_all_six_tasks():
    cfg = load_config("c1_homogeneous")
    assert cfg.is_homogeneous
    assert cfg.task_set == "six_step"
    assert {t for t in cfg.models} == set(SIX_STEP_ORDER)
    assert cfg.controller is None
    assert cfg.max_iterations == 5 and cfg.max_retries == 5


def test_c2_assigns_the_declared_model_per_phase():
    cfg = load_config("c2_heterogeneous")
    assert not cfg.is_homogeneous
    assert cfg.controller is None, "C2 must have no controller; that is C3's variable"
    phases = {
        "qwen2.5:7b": ["T1", "T2", "T3"],
        "mistral:7b": ["T4"],
        "deepseek-coder:6.7b": ["T5"],
        "starcoder2:7b": ["T6"],
    }
    for model, task_ids in phases.items():
        for task_id in task_ids:
            assert cfg.models[task_id].model == model, f"{task_id} should use {model}"


def test_c2_matches_c1_on_every_controlled_variable():
    """Only the model map may differ between C1 and C2 — everything else is held."""
    c1, c2 = load_config("c1_homogeneous"), load_config("c2_heterogeneous")
    assert c1.max_iterations == c2.max_iterations
    assert c1.max_retries == c2.max_retries
    assert c1.upstream_char_limit == c2.upstream_char_limit
    for task_id in c1.task_ids:
        a, b = c1.models[task_id], c2.models[task_id]
        assert (a.temperature, a.top_p, a.num_ctx, a.max_tokens) == \
               (b.temperature, b.top_p, b.num_ctx, b.max_tokens)
    assert (c1.judge is None) == (c2.judge is None)
    if c1.judge and c2.judge:
        assert c1.judge.model == c2.judge.model, "the judge must not vary across configs"
    assert c1.fingerprint() != c2.fingerprint()


def test_c3_model_map_is_identical_to_c2():
    """Controller presence must be the ONLY difference between C2 and C3.

    If the model maps ever diverge, the C2-vs-C3 comparison stops being a test
    of the controller and becomes a confounded comparison of two model mixes.
    """
    c2, c3 = load_config("c2_heterogeneous"), load_config("c3_heterogeneous_controller")
    for task_id in c2.task_ids:
        assert c2.models[task_id] == c3.models[task_id], \
            f"{task_id} differs between C2 and C3"
    assert c2.controller is None
    assert c3.controller is not None
    assert c3.controller.model == "gemma2:9b-instruct-q6_K"
    assert c2.max_iterations == c3.max_iterations
    assert c2.max_retries == c3.max_retries
    assert c2.upstream_char_limit == c3.upstream_char_limit
    assert (c2.judge is None) == (c3.judge is None)


def test_c3_controller_policy_is_loaded():
    cfg = load_config("c3_heterogeneous_controller")
    assert cfg.controller_policy["max_consistency_rounds"] >= 1
    assert set(cfg.controller_policy["checks"]) == {
        "traceability", "schema", "cross_phase"
    }


def test_controller_is_absent_from_c1_and_c2():
    for name in ("c1_homogeneous", "c2_heterogeneous"):
        assert load_config(name).controller is None


def test_run_results_root_can_be_isolated_from_primary_results(tmp_path):
    assert cli.results_root_for(None) == cli.RESULTS_ROOT
    assert cli.results_root_for(str(tmp_path)) == tmp_path


def test_config_fingerprint_is_stable_and_sensitive():
    a = load_config("c1_homogeneous")
    b = load_config("c1_homogeneous")
    assert a.fingerprint() == b.fingerprint()
    import dataclasses
    mutated = dataclasses.replace(a, max_iterations=3)
    assert mutated.fingerprint() != a.fingerprint()


@pytest.mark.parametrize("key", available_case_studies())
def test_case_study_loads_and_hides_rationale(key):
    case = load_case_study(key)
    assert case.system_description
    # The "why this domain" rationale must never reach the agents.
    assert "Why this domain" not in case.system_description
    assert "baseline" not in case.system_description.lower()
    assert case.requirements and case.concepts and case.operations and case.invariants


def test_every_case_study_has_a_config_available():
    assert "c1_homogeneous" in available_configs()
    assert available_case_studies() == ["cs1_ucras", "cs2_shems", "cs3_pllrs", "cs4_ckms"]


def test_cs3_is_complexity_matched_to_ucras():
    ucras = load_case_study("cs1_ucras")
    library = load_case_study("cs3_pllrs")

    assert len(library.ground_truth["actors"]) == len(ucras.ground_truth["actors"]) == 3
    assert len(library.requirements) == len(ucras.requirements) == 17
    assert len(library.concepts) == len(ucras.concepts) == 8
    assert len(library.operations) == len(ucras.operations) == 9
    assert len(library.invariants) == len(ucras.invariants) == 5
    assert library.ground_truth["java_package"] == "pllrs"


def test_cs4_is_complexity_matched_to_ucras():
    ucras = load_case_study("cs1_ucras")
    ckms = load_case_study("cs4_ckms")

    assert len(ckms.ground_truth["actors"]) == len(ucras.ground_truth["actors"]) == 3
    assert len(ckms.requirements) == len(ucras.requirements) == 17
    assert len(ckms.concepts) == len(ucras.concepts) == 8
    assert len(ckms.operations) == len(ucras.operations) == 9
    assert len(ckms.invariants) == len(ucras.invariants) == 5
    assert ckms.ground_truth["java_package"] == "ckms"


# ------------------------------------------------------------------ tasks


def test_nine_tasks_with_acyclic_upstream():
    assert list(TASKS) == TASK_ORDER
    seen: set[str] = set()
    for task_id in TASK_ORDER:
        spec = TASKS[task_id]
        assert all(dep in seen for dep in spec.upstream), f"{task_id} depends on a later task"
        seen.add(task_id)


def test_prompts_are_domain_agnostic():
    """Only T1 injects the system description; no prompt names a case study."""
    for task_id, spec in TASKS.items():
        text = spec.instructions + spec.review_criteria
        for banned in ("UCRAS", "SHEMS", "TORS", "Tour Online", "Smart Wallet"):
            assert banned not in text, f"{task_id} leaks domain text: {banned}"
    assert "{system_description}" in TASKS["T1"].instructions


# ------------------------------------------------------------------ validators


def test_validators_reject_empty_and_filler():
    for fn in validators.VALIDATORS.values():
        assert fn("") is False
        assert fn("Thought: I should think about this") is False


def test_requirements_validator():
    good = "Functional Requirements:\n FR1: user registers.\n FR2: user drops.\n" * 2
    assert validators.valid_requirements(good)
    assert not validators.valid_requirements("Here is a list of things to do sometime soon ok")


def test_strip_thought_block():
    assert validators.strip_thought_block("ARTIFACT\nThought: blah") == "ARTIFACT"
    assert validators.strip_thought_block(None) == ""


# ------------------------------------------------------------------ java extraction


IMPL_MD = """
Here is the implementation.

```java
// File: Student.java
package wrongpkg;
public class Student {
    private String id;
    public Student(String id) { this.id = id; }
    public String getId() { return id; }
}
```

```java
public class Course {
    private String code;
    public Course(String code) { this.code = code; }
    public String getCode() { return code; }
}
public class Section {
    private int capacity;
    public Section(int capacity) { this.capacity = capacity; }
    public int getCapacity() { return capacity; }
}
```
"""

TEST_MD = """
```java
// File: StudentTest.java
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
public class StudentTest {
    @Test
    void testId() { assertEquals("s1", new Student("s1").getId()); }
}
```
"""


def test_extract_java_splits_multiclass_blocks_and_rewrites_package():
    files = javabuild.extract_java(IMPL_MD, "ucras")
    names = sorted(f.filename for f in files)
    assert names == ["Course.java", "Section.java", "Student.java"]
    for f in files:
        assert f.source.startswith("package ucras;")
        assert "wrongpkg" not in f.source
        assert not f.is_test


def test_extract_java_flags_tests():
    files = javabuild.extract_java(TEST_MD, "ucras", as_test=True)
    assert len(files) == 1 and files[0].is_test
    assert files[0].filename == "StudentTest.java"


def test_extract_java_handles_unfenced_code():
    files = javabuild.extract_java("public class Foo { public int x() { return 1; } }", "p")
    assert [f.filename for f in files] == ["Foo.java"]


def test_extract_java_on_garbage_returns_nothing():
    assert javabuild.extract_java("no code here, only prose about classes", "p") == []


# Regression: a real T8 artifact put every class inside ONE fence, each with its
# own `// File:` header AND its own `package` line. Computing the shared header
# from the last package line in the block discarded nearly every split point, so
# only the first class survived and the build failed on trailing class bodies.
MULTI_FILE_ONE_FENCE = """
Here is the Java implementation:

```java
// File: Student.java
package ucras;

public class Student {
    private String name;
    public Student(String name) { this.name = name; }
    public String getName() { return name; }
}

// File: Course.java
package ucras;

public class Course {
    private String code;
    public Course(String code) { this.code = code; }
    public String getCode() { return code; }
}

// File: Section.java
package ucras;

public class Section {
    private int capacity;
    public Section(int capacity) { this.capacity = capacity; }
    public int getCapacity() { return capacity; }
}
```
"""


def test_extract_java_splits_file_headers_inside_one_fence():
    files = javabuild.extract_java(MULTI_FILE_ONE_FENCE, "ucras")
    assert sorted(f.filename for f in files) == ["Course.java", "Section.java", "Student.java"]
    for f in files:
        # Exactly one package declaration per file, and no leaked sibling class.
        assert f.source.count("package ucras;") == 1
        assert f.source.count("public class") == 1


@pytest.mark.slow
def test_multi_file_one_fence_actually_compiles(tmp_path):
    rep = javabuild.build_and_test(MULTI_FILE_ONE_FENCE, "", "ucras", tmp_path / "java")
    assert rep.compile_ok, rep.compile_log[-2000:]
    assert len(rep.main_files) == 3


@pytest.mark.slow
def test_build_and_test_compiles_and_runs(tmp_path):
    """End-to-end compile+test of extracted code; needs maven and the network once."""
    rep = javabuild.build_and_test(IMPL_MD, TEST_MD, "ucras", tmp_path / "java")
    assert rep.main_files == ["Course.java", "Section.java", "Student.java"]
    assert rep.compile_ok, rep.compile_log[-2000:]
    assert rep.tests_total == 1 and rep.tests_failed == 0 and rep.tests_errors == 0


# ------------------------------------------------------------------ evaluation


GOOD_CODE = """
package ucras;
public class Student { private String id; private java.util.List<String> holds; }
public class Course { private String code; private java.util.List<String> prerequisites; }
public class Section { private int capacity; private int enrolledCount; }
public class Waitlist { private int position; public void promote() {} }
public class Registration {
    public boolean registerForCourse(String studentId, String sectionId) {
        if (!checkPrerequisites(studentId, sectionId)) return false;
        return true;
    }
    public boolean checkPrerequisites(String s, String c) { return true; }
    public boolean joinWaitlist(String s, String c) { return true; }
    public boolean dropCourse(String s, String c) { return true; }
    public boolean placeHold(String s, String t, String r) { return true; }
}
"""


def test_completeness_without_judge_is_strict_binary():
    """No judge => symbol evidence alone decides, 1.0 or 0.0 — never capped at 0.5."""
    case = load_case_study("cs1_ucras")
    score, items = evaluate_completeness(case, GOOD_CODE, judge=None)
    assert all(i.score in (0.0, 1.0) for i in items)
    assert any(i.score == 1.0 for i in items)
    assert score == sum(1 for i in items if i.symbol_hit) / len(items)


def test_completeness_is_zero_on_empty_code():
    case = load_case_study("cs1_ucras")
    score, _ = evaluate_completeness(case, "", judge=None)
    assert score == 0.0


def test_consistency_reports_missing_traces():
    case = load_case_study("cs1_ucras")
    artifacts = {"T7": "class Student\nclass Course\nclass Nonexistent"}
    score, detail = evaluate_consistency(case, artifacts, GOOD_CODE)
    assert 0.0 < score < 1.0
    assert "Nonexistent" in detail["design_classes_missing"]
    assert "Student" in detail["design_classes_in_code"]
    assert set(detail["operations_missing"]) <= {o["name"] for o in case.operations}





def test_baseline_validity_matches_metric_definition():
    trace = {"tasks": [
        {"task_id": "T1", "approved": True, "attempts": [{"valid": True}]},
        {"task_id": "T2", "approved": False, "attempts": [{"valid": True}]},
        {"task_id": "T3", "approved": False, "attempts": [{"valid": False}]},
    ]}
    v = baseline_task_validity(trace)
    assert v == {"T1": 1.0, "T2": 0.5, "T3": 0.0}


# ------------------------------------------------------------------ statistics


def _row(config, case, seed, c, s):
    return {"run_dir": "x", "config": config, "case_study": case, "seed": seed,
            "completeness": c, "consistency": s,
            "compile_ok": True, "tests_total": 1, "tests_failed": 0, "tests_errors": 0}


def test_summary_and_single_run_has_no_test():
    rows = [_row("c1_homogeneous", "cs1_ucras", 1, 0.5, 0.6)]
    summ = report.summarize(rows)
    assert summ["c1_homogeneous|cs1_ucras"]["n"] == 1
    assert summ["c1_homogeneous|cs1_ucras"]["completeness"]["sd"] is None
    comp = report.compare(rows)
    assert comp["tests"] == []          # nothing to compare against


def test_pairwise_comparison_with_multiple_seeds():
    rows = (
        [_row("c1", "cs1", i, 0.4 + i * 0.01, 0.5) for i in range(1, 6)]
        + [_row("c2", "cs1", i, 0.7 + i * 0.01, 0.6) for i in range(1, 6)]
    )
    comp = report.compare(rows)
    entry = next(t for t in comp["tests"] if t["metric"] == "completeness")
    assert entry["test"] == "wilcoxon_signed_rank"      # matched seeds => paired
    assert entry["cliffs_delta"] == -1.0                 # c1 strictly below c2
    assert entry["p"] is not None and "p_holm" in entry


def test_holm_correction_is_monotone():
    adj = report._holm([0.01, 0.02, 0.03])
    assert adj == sorted(adj)
    assert all(a >= p for a, p in zip(adj, [0.01, 0.02, 0.03]))


def test_markdown_report_renders(tmp_path):
    rows = [_row("c1_homogeneous", "cs1_ucras", 1, 0.5, 0.6)]
    rep = {"n_runs": 1, "summary": report.summarize(rows),
           "comparisons": report.compare(rows), "rows": rows}
    md = report.render_markdown(rep)
    assert "Final-output metrics" in md and "c1_homogeneous" in md
    assert "Completeness" in md and "Consistency" in md
    assert "descriptive only" in md


def test_metrics_focused_on_completeness_and_consistency():
    assert report.METRICS == ["completeness", "consistency"]
    rows = [_row("c1_homogeneous", "cs1_ucras", 1, 0.8, 0.6)]
    summ = report.summarize(rows)
    entry = summ["c1_homogeneous|cs1_ucras"]
    assert "completeness" in entry and "consistency" in entry
    assert "correctness" not in entry
    assert entry["completeness"]["mean"] == 0.8
    assert entry["consistency"]["mean"] == 0.6





# ------------------------------------------------------------------ context pinning


def test_context_tag_naming():
    from maspipe.ollama_models import context_tag
    assert context_tag("llama3:8b", 8192) == "llama3:8b-ctx8k"
    assert context_tag("qwen2.5:7b", 16384) == "qwen2.5:7b-ctx16k"
    assert context_tag("mistral:7b", 6000) == "mistral:7b-ctx6000"


def test_ensure_context_model_is_a_noop_without_num_ctx():
    from maspipe.ollama_models import ensure_context_model
    tag, note = ensure_context_model("llama3:8b", None)
    assert tag == "llama3:8b" and "default" in note


def test_context_pin_failure_is_loud_not_silent():
    """An unpinnable model must raise, never fall back to the served default.

    A silent fallback would let one configuration run at 8192 context while
    another ran at the Ollama default, which is a confound.
    """
    from maspipe.ollama_models import ContextPinError, ensure_context_model
    with pytest.raises(ContextPinError):
        ensure_context_model("definitely-not-a-real-model:0b", 8192)
    # Opt-out remains available for non-experimental use.
    tag, note = ensure_context_model(
        "definitely-not-a-real-model:0b", 8192, strict=False
    )
    assert tag == "definitely-not-a-real-model:0b" and "default" in note


def test_all_configured_models_can_be_pinned():
    """Every model in every config must already have its pinned tag available."""
    from maspipe.config import available_configs, load_config
    from maspipe.ollama_models import context_tag, model_exists
    missing = []
    for name in available_configs():
        cfg = load_config(name)
        specs = list(cfg.models.values())
        if cfg.judge:
            specs.append(cfg.judge)
        if cfg.controller:
            specs.append(cfg.controller)
        for spec in specs:
            if spec.provider == "ollama" and spec.num_ctx:
                tag = context_tag(spec.model, spec.num_ctx)
                if not model_exists(tag):
                    missing.append(f"{name}: {tag}")
    assert not missing, f"pinned models not built yet: {sorted(set(missing))}"


def test_llm_kwargs_never_include_num_ctx():
    """num_ctx must not be sent per request: the OpenAI-compatible client rejects it."""
    import inspect
    from maspipe import pipeline as pl
    src = inspect.getsource(pl._build_llm)
    assert 'kwargs["num_ctx"]' not in src


# -- resuming an interrupted run ---------------------------------------------------


def _fake_task_record(task_id: str, chars: int = 100) -> dict:
    spec = SIX_STEP_TASKS[task_id]
    return {
        "task_id": task_id,
        "name": spec.name,
        "model": "ollama/x",
        "approved": True,
        "fallback_used": False,
        "iterations_used": 1,
        "attempts": [{"iteration": 1, "retry": 1, "valid": True, "chars": chars,
                      "seconds": 1.0, "prompt_tokens": 10, "completion_tokens": 20,
                      "error": None}],
        "reviews": [{"iteration": 1, "approved": True, "verdict": "APPROVED",
                     "seconds": 1.0, "prompt_tokens": 5, "completion_tokens": 5}],
        "seconds": 2.0,
        "artifact_chars": chars,
    }


def _write_partial_run(dirpath: pathlib.Path, cfg, case, task_ids: list[str]) -> None:
    (dirpath / "artifacts").mkdir(parents=True, exist_ok=True)
    for t in task_ids:
        (dirpath / "artifacts" / SIX_STEP_TASKS[t].artifact_filename).write_text(f"body of {t}\n")
    (dirpath / "trace.json").write_text(json.dumps({
        "config": cfg.name,
        "config_fingerprint": cfg.fingerprint(),
        "case_study": case.key,
        "seed": 1,
        "tasks": [_fake_task_record(t) for t in task_ids],
    }))


def _pipeline_for(cfg, case, out_dir):
    from maspipe.pipeline import Pipeline
    p = Pipeline.__new__(Pipeline)          # no model resolution / no network
    p.config, p.case_study, p.seed = cfg, case, 1
    p.task_order, p.tasks_map = SIX_STEP_ORDER, SIX_STEP_TASKS
    p.out_dir = out_dir
    p.artifacts, p.results, p.model_notes = {}, {}, {}
    p.controller = None
    p.orchestrator = None
    p.log = lambda *a, **k: None
    (out_dir / "artifacts").mkdir(parents=True, exist_ok=True)
    return p


def test_resume_adopts_completed_prefix(tmp_path):
    cfg, case = load_config("c3_heterogeneous_controller"), load_case_study("cs2_shems")
    prior = tmp_path / "prior"
    done = SIX_STEP_ORDER[:5]
    _write_partial_run(prior, cfg, case, done)

    p = _pipeline_for(cfg, case, tmp_path / "new")
    adopted = p.adopt_completed(prior)

    assert adopted == done
    assert "T6" not in p.results, "the unfinished task must NOT be adopted"
    assert p.artifacts["T5"] == "body of T5\n"
    # artifacts are copied into the new run so it is self-contained
    assert (tmp_path / "new" / "artifacts" / SIX_STEP_TASKS["T1"].artifact_filename).exists()


def test_resume_stops_at_first_gap_instead_of_skipping_it(tmp_path):
    """A task must never be resumed on top of a missing dependency."""
    cfg, case = load_config("c3_heterogeneous_controller"), load_case_study("cs2_shems")
    prior = tmp_path / "prior"
    _write_partial_run(prior, cfg, case, ["T1", "T2", "T3", "T4"])
    # punch a hole: T3's artifact is empty
    (prior / "artifacts" / SIX_STEP_TASKS["T3"].artifact_filename).write_text("   \n")

    p = _pipeline_for(cfg, case, tmp_path / "new")
    assert p.adopt_completed(prior) == ["T1", "T2"]
    assert "T4" not in p.results


def test_resume_refuses_mismatched_config(tmp_path):
    """Resuming across configurations would silently mix C2 and C3 artifacts."""
    c2, c3 = load_config("c2_heterogeneous"), load_config("c3_heterogeneous_controller")
    case = load_case_study("cs2_shems")
    prior = tmp_path / "prior"
    _write_partial_run(prior, c2, case, ["T1", "T2"])

    p = _pipeline_for(c3, case, tmp_path / "new")
    with pytest.raises(ValueError, match="fingerprint"):
        p.adopt_completed(prior)


def test_resume_refuses_mismatched_seed(tmp_path):
    cfg, case = load_config("c3_heterogeneous_controller"), load_case_study("cs2_shems")
    prior = tmp_path / "prior"
    _write_partial_run(prior, cfg, case, ["T1"])
    trace = json.loads((prior / "trace.json").read_text())
    trace["seed"] = 7
    (prior / "trace.json").write_text(json.dumps(trace))

    p = _pipeline_for(cfg, case, tmp_path / "new")
    with pytest.raises(ValueError, match="seed"):
        p.adopt_completed(prior)


def test_run_does_not_rerun_resumed_tasks(tmp_path):
    cfg, case = load_config("c3_heterogeneous_controller"), load_case_study("cs2_shems")
    prior = tmp_path / "prior"
    _write_partial_run(prior, cfg, case, SIX_STEP_ORDER[:5])

    p = _pipeline_for(cfg, case, tmp_path / "new")
    p.adopt_completed(prior)
    ran: list[str] = []
    p.run_task = lambda t: ran.append(t)      # type: ignore[assignment]
    p.run()
    assert ran == ["T6"], "only the unfinished task may be generated"


def test_controller_ledger_carries_forward(tmp_path):
    from maspipe.controller import Controller, LedgerEntry
    cfg = load_config("c3_heterogeneous_controller")
    case = load_case_study("cs2_shems")
    c = Controller.__new__(Controller)
    c.spec, c.case_study, c.seed = cfg.controller, case, 1
    c.ledger = []
    path = tmp_path / "controller_ledger.json"
    path.write_text(json.dumps({"interventions": [
        {"task_id": "T7", "round_index": 1, "passed": False, "findings": ["a"],
         "deterministic_findings": [], "semantic_findings": ["a"],
         "revised": True, "seconds": 3.0},
        {"task_id": "T9", "round_index": 1, "passed": True, "findings": [],
         "deterministic_findings": [], "semantic_findings": [],
         "revised": False, "seconds": 1.0},
    ]}))
    n = c.adopt_ledger(path, ["T7"])          # T9 was NOT resumed
    assert n == 1
    assert [e.task_id for e in c.ledger] == ["T7"]
    assert isinstance(c.ledger[0], LedgerEntry)


def test_all_four_configs_share_every_controlled_variable():
    """One instrument, one protocol: only model assignment and controller vary."""
    names = ["c1_homogeneous", "c2_heterogeneous",
             "c3_heterogeneous_controller", "c4_homogeneous_controller"]
    cfgs = {n: load_config(n) for n in names}
    ref = cfgs["c1_homogeneous"]
    for name, cfg in cfgs.items():
        assert cfg.max_iterations == ref.max_iterations, name
        assert cfg.max_retries == ref.max_retries, name
        assert cfg.upstream_char_limit == ref.upstream_char_limit, name
        assert (cfg.judge is None) == (ref.judge is None), \
            f"{name}: judge must match every other config"
        for task_id in ref.task_ids:
            a, b = ref.models[task_id], cfg.models[task_id]
            assert (a.temperature, a.top_p, a.num_ctx, a.max_tokens) == \
                   (b.temperature, b.top_p, b.num_ctx, b.max_tokens), \
                f"{name}/{task_id}: decoding or context differs"
    fps = {n: c.fingerprint() for n, c in cfgs.items()}
    assert len(set(fps.values())) == len(names), f"configs must be distinguishable: {fps}"


# -- the fixed acceptance suite (ground-truth behavioural term) ---------------------


def _build(**kw):
    """A BuildReport with only the fields a test cares about."""
    import dataclasses as dc
    from maspipe.javabuild import BuildReport
    base = dict(main_files=["A.java"], test_files=[], compile_ok=True, compile_errors=0,
                compile_log="", tests_ran=False, tests_total=0, tests_failed=0,
                tests_errors=0, tests_skipped=0, test_log="")
    base.update(kw)
    names = {f.name for f in dc.fields(BuildReport)}
    return BuildReport(**{k: v for k, v in base.items() if k in names})


def test_acceptance_suite_exists_for_every_case_study():
    """A missing suite silently removes the behavioural term from correctness."""
    root = pathlib.Path(__file__).resolve().parents[1] / "acceptance"
    assert (root / "common" / "Probe.java").exists()
    assert (root / "common" / "Generated.java").exists()
    for key in available_case_studies():
        suite = list((root / key).glob("*Test.java"))
        assert suite, f"no acceptance suite for {key}"


def test_acceptance_suite_covers_every_ground_truth_invariant():
    """Each invariant needs a test, or correctness silently ignores it."""
    root = pathlib.Path(__file__).resolve().parents[1] / "acceptance"
    for key in available_case_studies():
        case = load_case_study(key)
        text = "\n".join(p.read_text() for p in (root / key).glob("*Test.java"))
        for inv in case.invariants:
            n = inv["id"].replace("INV", "")
            assert f"inv{n}" in text.lower(), \
                f"{key}: {inv['id']} has no acceptance test"


def test_acceptance_tests_are_reflective_only():
    """Direct references to generated types would turn a rename into a build error.

    A compile failure in the suite reports zero tests run, which is exactly the
    defect the suite exists to remove — so the tests must never import or name a
    generated class at compile time.
    """
    root = pathlib.Path(__file__).resolve().parents[1] / "acceptance"
    for key in available_case_studies():
        case = load_case_study(key)
        pkg = case.ground_truth.get("java_package", "app")
        for path in (root / key).glob("*Test.java"):
            src = path.read_text()
            assert f"import {pkg}." not in src, f"{path.name} imports generated code"
            for concept in case.ground_truth.get("concepts", [])[:6]:
                name = concept if isinstance(concept, str) else concept.get("name", "")
                if name:
                    assert f"new {name}(" not in src, \
                        f"{path.name} instantiates generated type {name} directly"





def test_t8_prompt_is_unchanged_from_the_reported_runs():
    """The T8 prompt is frozen: it must reproduce the runs that were reported.

    A probe showed the prompt never asks for `import` statements, which is a real
    weakness in the instrument and a documented limitation. Adding that
    instruction was tried and measured: it moved Qwen2.5-Coder from 18 to 16
    compile errors and still did not compile, so it would not have rescued the
    heterogeneous arms. It was reverted because changing shared prompt text
    invalidates every completed run, and the reported results must be
    regenerable from this code. Any future change here REQUIRES regenerating all
    five configurations before the comparison is valid again.
    """
    text = TASKS["T8"].instructions
    assert "Include every `import`" not in text, \
        "prompt was changed: every configuration must be regenerated before reporting"
    assert "no `TODO`, no omitted method bodies" in text


def test_task_prompts_are_shared_across_configs():
    """Prompts live in tasks.py, not in any config, so all arms get the same text."""
    import inspect
    from maspipe import config as cfgmod
    src = inspect.getsource(cfgmod)
    assert "instructions" not in src, \
        "task instructions must not be configurable per arm"
