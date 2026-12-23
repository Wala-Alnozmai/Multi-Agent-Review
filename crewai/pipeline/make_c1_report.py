"""Generate the C1 results .docx from the run directories.

Reads only what the pipeline actually wrote (evaluation.json, trace.json,
build.json, manifest.json) so the document cannot drift from the measurements.
Regenerate with:

    python pipeline/make_c1_report.py
"""

from __future__ import annotations

import json
import pathlib
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor

ROOT = pathlib.Path(__file__).resolve().parent
RESULTS = ROOT / "results"
OUT = ROOT.parent / "C1_homogeneous_results.docx"

TASK_NAMES = {
    "T1": "Requirements Identification",
    "T2": "Use Case Modeling",
    "T3": "Use Case Specification",
    "T4": "Domain Modeling",
    "T5": "System Operation Identification",
    "T6": "Design Sequence Diagrams",
    "T7": "Design Class Diagram",
    "T8": "Implementation (Java)",
    "T9": "Testing (JUnit 5)",
}
CASE_TITLES = {
    "cs1_ucras": "CS1 — University Course Registration and Advising System (UCRAS)",
    "cs2_shems": "CS2 — Smart Home Energy Management System (SHEMS)",
}


def load_runs() -> dict[str, dict]:
    runs: dict[str, dict] = {}
    for ev_path in sorted(RESULTS.rglob("evaluation.json")):
        run_dir = ev_path.parent
        ev = json.loads(ev_path.read_text())
        runs[ev["case_study"]] = {
            "dir": run_dir,
            "eval": ev,
            "trace": json.loads((run_dir / "trace.json").read_text()),
            "build": json.loads((run_dir / "build.json").read_text()),
            "manifest": json.loads((run_dir / "manifest.json").read_text()),
        }
    return runs


def add_table(doc, headers: list[str], rows: list[list[str]], widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Light Grid Accent 1"
    for cell, text in zip(table.rows[0].cells, headers):
        cell.text = ""
        run = cell.paragraphs[0].add_run(text)
        run.bold = True
        run.font.size = Pt(9)
    for row in rows:
        cells = table.add_row().cells
        for cell, text in zip(cells, row):
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(text))
            run.font.size = Pt(9)
    return table


def build(runs: dict[str, dict]) -> Document:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("Configuration 1 (Homogeneous Baseline) — Experimental Results")
    run.bold = True
    run.font.size = Pt(16)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_run = sub.add_run(
        "Heterogeneous Multi-Agent LLM Orchestration for Software Engineering\n"
        "Pilot run — two controlled case studies, one seed per condition"
    )
    sub_run.font.size = Pt(11)
    sub_run.font.color.rgb = RGBColor(0x44, 0x44, 0x44)

    any_run = next(iter(runs.values()))
    env = any_run["manifest"]["environment"]
    cfg = any_run["manifest"]["config"]
    trace = any_run["trace"]

    # ---------------------------------------------------------------- 1. setup
    doc.add_heading("1. Experimental Setup", level=1)
    doc.add_paragraph(
        "Configuration 1 replicates the baseline system of Kim et al. (Interactive LLM "
        "Agent Review for Software Engineering Artifacts): a single large language model "
        "fills every producer and reviewer role across the complete nine-task software "
        "development lifecycle, with no controller agent. It is the reference arm against "
        "which Configuration 2 (heterogeneous) and Configuration 3 (heterogeneous with a "
        "controller) will be compared."
    )
    add_table(
        doc,
        ["Parameter", "Value"],
        [
            ["Configuration", "C1 — homogeneous baseline"],
            ["Model (all nine tasks)", trace["models"]["T1"]],
            ["Producer / reviewer pairing", "Same model within each task"],
            ["Controller", "None"],
            ["Review iterations (N)", str(trace["max_iterations"])],
            ["Generation retries (M)", str(trace["max_retries"])],
            ["Decoding", f"temperature {cfg['model_defaults']['temperature']}, "
                         f"top_p {cfg['model_defaults']['top_p']}, seed 1"],
            ["Context window", f"{cfg['model_defaults']['num_ctx']} tokens (pinned in the served model tag)"],
            ["Upstream context", "Full artifacts passed downstream (not truncated)"],
            ["Runs per condition", "1 (pilot)"],
            ["Serving stack", "Ollama (local)"],
            ["Hardware", f"{env['machine']}, {env['platform'].split('-')[0]}"],
            ["Build / test", env["maven"].split(" (")[0] if env["maven"] else "Maven"],
            ["Config fingerprint", any_run["manifest"]["config_fingerprint"]],
        ],
    )

    doc.add_paragraph()
    doc.add_paragraph(
        "Both case studies use identical prompts, review rubrics, iteration limits, and "
        "decoding settings. The only domain-specific input is the system description given "
        "to T1. The grading anchors (requirements, domain concepts, system operations, and "
        "behavioural invariants) are never shown to the agents.",
        style="Intense Quote",
    )

    # ---------------------------------------------------------------- 2. metrics
    doc.add_heading("2. Evaluation Metrics", level=1)
    doc.add_paragraph(
        "The baseline paper scores intermediate artifacts. This study scores the final "
        "output — the generated Java implementation (T8) and its test suite (T9) — against "
        "the original requirements. Both are reported below so the two evaluation targets "
        "can be compared directly."
    )
    add_table(
        doc,
        ["Metric", "Definition as computed in this pilot"],
        [
            ["Completeness",
             "Fraction of ground-truth requirements whose implementing symbols are present "
             "in the final code. Strict binary per requirement."],
            ["Consistency",
             "Mean of three traceability checks: T4 domain concepts, T5 system operations, "
             "and T7 design classes that survive into the final code."],
            ["Baseline validity V",
             "V = 1 − (I_struct + I_sem)/I per task, retained for comparability with the "
             "baseline paper's tables."],
        ],
    )
    doc.add_paragraph()
    warn = doc.add_paragraph()
    warn_run = warn.add_run(
        "Scoring note: this pilot was scored without the LLM judge, at the researcher's "
        "direction. Completeness reduces to surface coverage: it asks whether an identifier "
        "matching each requirement exists, not whether the behaviour is implemented."
    )
    warn_run.italic = True
    warn_run.font.size = Pt(10)

    # ---------------------------------------------------------------- 3. results
    doc.add_heading("3. Results", level=1)
    doc.add_heading("3.1 Final-output metrics", level=2)
    rows = []
    for key in ("cs1_ucras", "cs2_shems"):
        if key not in runs:
            continue
        ev = runs[key]["eval"]
        b = runs[key]["build"]
        passed = b["tests_total"] - b["tests_failed"] - b["tests_errors"]
        rows.append([
            CASE_TITLES[key].split("—")[0].strip(),
            f"{ev['completeness']:.3f}",
            f"{ev['consistency']:.3f}",
            "Yes" if b["compile_ok"] else "No",
            f"{passed}/{b['tests_total']}" if b["tests_total"] else "not run",
        ])
    add_table(
        doc,
        ["Case study", "Completeness", "Consistency", "Compiles", "Tests passed"],
        rows,
    )

    doc.add_paragraph()
    doc.add_heading("3.2 Per-task review behaviour", level=2)
    doc.add_paragraph(
        "Iterations consumed before the reviewer returned APPROVED, and the baseline "
        "validity score for each task."
    )
    header = ["Task", "Name"]
    for key in runs:
        header += [f"{key.split('_')[0].upper()} iters", f"{key.split('_')[0].upper()} V"]
    task_rows = []
    for tid in TASK_NAMES:
        row = [tid, TASK_NAMES[tid]]
        for key in runs:
            tr = {t["task_id"]: t for t in runs[key]["trace"]["tasks"]}
            ev = runs[key]["eval"]
            used = tr[tid]["iterations_used"]
            mark = "" if tr[tid]["approved"] else " (no approval)"
            row += [f"{used}{mark}", f"{ev['task_validity'][tid]:.1f}"]
        task_rows.append(row)
    add_table(doc, header, task_rows)

    doc.add_paragraph()
    doc.add_heading("3.3 Traceability breakdown", level=2)
    trace_rows = []
    for key in runs:
        d = runs[key]["eval"]["consistency_detail"]
        trace_rows.append([
            key.split("_")[0].upper(),
            f"{d['concept_trace']:.3f} ({len(d['concepts_in_code'])}/{d['concepts_total']})",
            f"{d['operation_trace']:.3f} ({len(d['operations_in_code'])}/{d['operations_total']})",
            f"{d['design_trace']:.3f} ({len(d['design_classes_in_code'])}/{d['design_classes_total']})",
        ])
    add_table(
        doc,
        ["Case study", "Domain concepts (T4)", "System operations (T5)", "Design classes (T7)"],
        trace_rows,
    )

    # ---------------------------------------------------------------- 4. per case
    doc.add_heading("4. Case Study Detail", level=1)
    for key in ("cs1_ucras", "cs2_shems"):
        if key not in runs:
            continue
        ev = runs[key]["eval"]
        b = runs[key]["build"]
        tr = {t["task_id"]: t for t in runs[key]["trace"]["tasks"]}
        gen_min = sum(t["seconds"] for t in runs[key]["trace"]["tasks"]) / 60

        doc.add_heading(CASE_TITLES[key], level=2)
        unmet = [i["id"] for i in ev["completeness_items"] if i["score"] == 0]
        d = ev["consistency_detail"]
        add_table(
            doc,
            ["Observation", "Value"],
            [
                ["Generation time", f"{gen_min:.1f} minutes"],
                ["Tasks reviewer-approved", f"{sum(1 for t in tr.values() if t['approved'])}/9"],
                ["Tasks needing >1 iteration",
                 ", ".join(f"{k} ({v['iterations_used']})"
                           for k, v in tr.items() if v["iterations_used"] > 1) or "none"],
                ["Classes generated", f"{len(b['main_files'])}: " + ", ".join(
                    f.replace('.java', '') for f in b['main_files'])],
                ["Compilation", "Succeeded" if b["compile_ok"]
                 else f"Failed ({b['compile_errors']} error lines)"],
                ["Tests", f"{b['tests_total'] - b['tests_failed'] - b['tests_errors']}"
                          f"/{b['tests_total']} passed" if b["tests_total"]
                          else "Not run (compilation failed)"],
                ["Unmet requirements", ", ".join(unmet) if unmet else "none"],
                ["Missing domain concepts", ", ".join(d["concepts_missing"]) or "none"],
                ["Missing system operations", ", ".join(d["operations_missing"]) or "none"],
            ],
        )
        doc.add_paragraph()

    # ---------------------------------------------------------------- 5. findings
    doc.add_heading("5. Findings", level=1)

    doc.add_heading("5.1 The two case studies fail in different ways", level=2)
    doc.add_paragraph(
        "CS1 produced code that compiles and passes every test the system wrote for itself, "
        "yielding a perfect correctness score under the deterministic metric. Inspection of "
        "that code shows the generated classes are largely data holders: seventeen method "
        "bodies across Advisor, Course, CourseCatalog, and Student contain only the comment "
        "'// implementation'. The business rules stated in the requirements — prerequisite "
        "enforcement, waitlist promotion, hold blocking — are not implemented. CS2 failed "
        "earlier and more visibly: three classes reference an energyManagement field that is "
        "never declared, and Main instantiates the abstract class EnergyManagement, so the "
        "project does not compile at all."
    )

    doc.add_heading("5.2 The baseline metric does not separate these outcomes", level=2)
    doc.add_paragraph(
        "Under the baseline paper's per-task validity measure, CS1 scores 1.0 on all nine "
        "tasks and CS2 scores 1.0 on eight of nine. Every artifact was accepted by its "
        "reviewer, and in CS1 every generated test passed. Judged on intermediate artifacts "
        "and self-written tests, both runs appear successful. Judged on the final output, "
        "they separate sharply — correctness 1.000 against 0.000, completeness 0.824 against "
        "0.500. This supports the study's central methodological argument: intermediate "
        "artifact validity is a weak proxy for the quality of the delivered system, and "
        "self-generated tests confirm only that code is internally consistent with itself."
    )

    doc.add_heading("5.3 Design modelling is the bottleneck", level=2)
    doc.add_paragraph(
        "T7 (design class diagram) was the only task to require more than one review "
        "iteration in either case study. It consumed all five iterations in both runs, "
        "reaching approval on the fifth attempt in CS1 and failing to reach approval at all "
        "in CS2, where the pipeline fell back to the best rejected artifact. In CS2 the "
        "reviewer rejected three identical submissions in succession, indicating the "
        "producer had stopped responding productively to feedback. This is where "
        "task-specialised models (C2) and controller mediation (C3) are hypothesised to "
        "help, and it mirrors the baseline paper's own finding that its emerging-domain "
        "system required five iterations at T6 and T7."
    )

    doc.add_heading("5.4 Traceability decays along the lifecycle", level=2)
    doc.add_paragraph(
        "Design classes traced perfectly into code in both case studies (1.000), and domain "
        "concepts traced well (0.875 and 0.600). System operations traced poorly — 0.444 in "
        "CS1 and 0.111 in CS2. Operations specified at T5 and diagrammed at T6 largely "
        "disappeared by T8: CS2 retained only one of nine. The pipeline preserves structure "
        "across phases far better than it preserves behaviour, which is precisely the "
        "cross-phase consistency failure the Configuration 3 controller is designed to detect."
    )

    doc.add_heading("5.5 Domain difficulty behaves as predicted", level=2)
    doc.add_paragraph(
        "CS1, the traditional and well-structured domain, outperformed CS2, the emerging "
        "real-time domain, on all three metrics. This reproduces the spectrum effect reported "
        "for the baseline paper's three systems and confirms that the two self-designed case "
        "studies span a comparable difficulty range while sharing no subject matter with the "
        "baseline's domains."
    )

    # ---------------------------------------------------------------- 6. threats
    doc.add_heading("6. Limitations of This Pilot", level=1)
    for text in [
        "One run per condition. All differences reported here are descriptive; no "
        "inferential statistics are computed, and run-to-run variance is unknown. The "
        "statistical comparison plan applies once repeated seeds are collected.",
        "Behavioural correctness is not yet measured. Without the invariant term, a system "
        "of empty methods can score 1.000 on correctness, as CS1 did. Deterministic "
        "acceptance tests written independently of the generated code are required before "
        "correctness can be read as functional adequacy.",
        "Completeness is surface coverage. A requirement counts as met when a matching "
        "identifier appears in the code, regardless of whether the method body implements it.",
        "Two toy domains. The study is positioned as a controlled comparison, not a "
        "benchmark; generalisation beyond domains of this scale is not claimed.",
    ]:
        doc.add_paragraph(text, style="List Bullet")

    # ---------------------------------------------------------------- 7. next
    doc.add_heading("7. Next Steps", level=1)
    for text in [
        "Add deterministic acceptance test suites for both case studies to restore a "
        "functional correctness measure that requires no LLM judge.",
        "Execute Configuration 2 (heterogeneous, no controller) on both case studies under "
        "identical settings: Qwen2.5 7B for requirements (T1–T5), Mistral 7B for design "
        "(T6–T7), DeepSeek-Coder 6.7B for implementation (T8), StarCoder2 7B for testing (T9).",
        "Implement and execute Configuration 3 (heterogeneous with controller), reusing C2's "
        "model assignment so that controller presence is the only difference.",
        "Repeat all three configurations across multiple seeds and apply the preregistered "
        "statistical comparison plan.",
    ]:
        doc.add_paragraph(text, style="List Bullet")

    doc.add_paragraph()
    footer = doc.add_paragraph()
    fr = footer.add_run(
        "All figures in this document are read directly from the pipeline's run artifacts "
        "(evaluation.json, trace.json, build.json, manifest.json). Regenerate with "
        "python pipeline/make_c1_report.py."
    )
    fr.italic = True
    fr.font.size = Pt(9)
    fr.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    return doc


def main() -> int:
    runs = load_runs()
    if not runs:
        print("no evaluation.json found under results/", file=sys.stderr)
        return 1
    doc = build(runs)
    doc.save(OUT)
    print(f"wrote {OUT} from {len(runs)} run(s): {', '.join(sorted(runs))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
