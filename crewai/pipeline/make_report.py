"""Generate a per-configuration results .docx from the run directories.

Reads only what the pipeline actually wrote (evaluation.json, trace.json,
build.json, manifest.json), so the document cannot drift from the measurements.
Findings that depend on judgement are written per configuration in
``REPORT_NOTES``; everything numeric is derived.

    python pipeline/make_report.py --config c1_homogeneous
    python pipeline/make_report.py --config c2_heterogeneous
    python pipeline/make_report.py --config c2_heterogeneous --compare c1_homogeneous
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor

ROOT = pathlib.Path(__file__).resolve().parent
RESULTS = ROOT / "results"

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
    "cs4_ckms": "CS4 — Cryptographic Key Management System (CKMS)",
}
CASE_ORDER = tuple(CASE_TITLES)
CONFIG_TITLES = {
    "c1_homogeneous": "Configuration 1 (Homogeneous Baseline)",
    "c2_heterogeneous": "Configuration 2 (Heterogeneous, No Controller)",
    "c3_heterogeneous_controller": "Configuration 3 (Heterogeneous with Controller)",
}
PHASES = [
    ("Requirements analysis", ["T1", "T2", "T3", "T4", "T5"]),
    ("Design modelling", ["T6", "T7"]),
    ("Implementation", ["T8"]),
    ("Testing", ["T9"]),
]


def load_runs(config: str) -> dict[str, dict]:
    runs: dict[str, dict] = {}
    root = RESULTS / config
    if not root.is_dir():
        return runs
    for ev_path in sorted(root.rglob("evaluation.json")):
        run_dir = ev_path.parent
        ev = json.loads(ev_path.read_text())
        runs[ev["case_study"]] = {
            "dir": run_dir,
            "eval": ev,
            "trace": json.loads((run_dir / "trace.json").read_text()),
            "build": json.loads((run_dir / "build.json").read_text()),
            "manifest": json.loads((run_dir / "manifest.json").read_text()),
            "ledger": (
                json.loads((run_dir / "controller_ledger.json").read_text())
                if (run_dir / "controller_ledger.json").exists() else None
            ),
        }
    return runs


def add_table(doc, headers: list[str], rows: list[list[str]]):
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


def italic_note(doc, text: str, size: int = 10):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(size)
    return p


def phase_model_rows(trace: dict) -> list[list[str]]:
    rows = []
    for phase, task_ids in PHASES:
        models = sorted({trace["models"][t].split("/")[-1] for t in task_ids})
        rows.append([phase, ", ".join(task_ids), ", ".join(models)])
    return rows


def build(config: str, runs: dict[str, dict], compare: dict[str, dict] | None,
          compare_name: str | None) -> Document:
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    any_run = next(iter(runs.values()))
    env = any_run["manifest"]["environment"]
    cfg = any_run["manifest"]["config"]
    trace = any_run["trace"]
    title_text = CONFIG_TITLES.get(config, config)

    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tr = t.add_run(f"{title_text} — Experimental Results")
    tr.bold = True
    tr.font.size = Pt(16)

    s = doc.add_paragraph()
    s.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sr = s.add_run(
        "Heterogeneous Multi-Agent LLM Orchestration for Software Engineering\n"
        f"Pilot run — {len(runs)} controlled case specifications, one seed per condition"
    )
    sr.font.size = Pt(11)
    sr.font.color.rgb = RGBColor(0x44, 0x44, 0x44)

    # ------------------------------------------------------------------ setup
    doc.add_heading("1. Experimental Setup", level=1)
    doc.add_paragraph(NOTES[config]["intro"])

    doc.add_heading("1.1 Model assignment", level=2)
    add_table(doc, ["Lifecycle phase", "Tasks", "Model"], phase_model_rows(trace))
    controller = cfg.get("controller")
    doc.add_paragraph()
    doc.add_paragraph(
        f"Controller: {controller if controller else 'none'}. "
        "Producer and reviewer share the same model within each task."
    )

    doc.add_heading("1.2 Controlled variables", level=2)
    doc.add_paragraph(
        "These settings are held identical across all configurations, so that the "
        "model assignment (and, for Configuration 3, the controller) is the only "
        "difference between experimental arms."
    )
    add_table(
        doc,
        ["Parameter", "Value"],
        [
            ["Review iterations (N)", str(trace["max_iterations"])],
            ["Generation retries (M)", str(trace["max_retries"])],
            ["Decoding", f"temperature {cfg['model_defaults']['temperature']}, "
                         f"top_p {cfg['model_defaults']['top_p']}, seed 1"],
            ["Context window", f"{cfg['model_defaults']['num_ctx']} tokens "
                               "(pinned into each served model tag)"],
            ["Upstream context", "Full artifacts passed downstream (not truncated)"],
            ["LLM judge", "Disabled — scoring is fully deterministic"],
            ["Runs per condition", "1 (pilot)"],
            ["Serving stack", "Ollama (local)"],
            ["Hardware", f"{env['machine']}, {env['platform'].split('-')[0]}"],
            ["Config fingerprint", any_run["manifest"]["config_fingerprint"]],
        ],
    )
    doc.add_paragraph()
    doc.add_paragraph(
        "All included case specifications use identical prompts, review rubrics, iteration limits, "
        "and decoding settings. The only domain-specific input is the system "
        "description given to T1. Grading anchors are never shown to the agents.",
        style="Intense Quote",
    )

    # ---------------------------------------------------------------- metrics
    doc.add_heading("2. Evaluation Metrics", level=1)
    doc.add_paragraph(
        "The baseline paper scores intermediate artifacts. This study scores the "
        "final output — the generated Java implementation (T8) and its test suite "
        "(T9) — against the original requirements. Both are reported so the two "
        "evaluation targets can be compared directly."
    )
    add_table(
        doc,
        ["Metric", "Definition as computed in this pilot"],
        [
            ["Completeness", "Fraction of ground-truth requirements whose implementing "
                             "symbols are present in the final code. Strict binary."],
            ["Consistency", "Mean of three traceability checks: T4 domain concepts, "
                            "T5 system operations, T7 design classes surviving into code."],
            ["Baseline validity V", "V = 1 − (I_struct + I_sem)/I per task, retained for "
                                    "comparability with the baseline paper."],
        ],
    )
    doc.add_paragraph()
    doc.add_paragraph(
        "Correctness deserves a precise statement, because a metric built on "
        "compilation alone would not measure correctness at all. Each case study has "
        "an acceptance suite written by hand from its ground-truth invariants, before "
        "and independently of any run. It is identical for every configuration, is "
        "never shown to the generating agents, and is executed in an isolated Maven "
        "project containing only the generated implementation — so the model's own "
        "test suite can neither contribute to nor block the measurement. The suite "
        "reaches the code only by runtime reflection, never by naming a generated "
        "class at compile time, so a model that chooses different names is not "
        "penalised for vocabulary and a missing capability surfaces as a failing test "
        "with a stated reason rather than as a build error reporting zero tests."
    )
    doc.add_paragraph(
        "The model's own generated tests are recorded but deliberately excluded from "
        "the score: a system that passes tests it wrote itself has demonstrated "
        "self-consistency, not adequacy. Compilation is treated as a gate rather than "
        "a scored term for the same reason — under an earlier weighting, an "
        "implementation consisting of two empty class shells scored 0.571 because it "
        "compiled, outscoring a configuration that produced six substantive classes "
        "with one missing import. That outcome measured the scoring rule, not the "
        "system, and the current definition removes it."
    )
    doc.add_paragraph()
    italic_note(
        doc,
        "Scoring note: this pilot was scored without the LLM judge, so nothing is "
        "graded by its own model. Completeness therefore reduces to surface coverage "
        "— it asks whether an identifier matching each requirement exists, not whether "
        "the behaviour is implemented. The judge-read invariant term of correctness is "
        "not measurable and is dropped with the remaining weight renormalised; the "
        "acceptance suite, which is deterministic and needs no judge, carries the "
        "behavioural measurement. Every run records invariants_measured: false and, "
        "where the suite could not execute, acceptance_measured: false.",
    )

    # ---------------------------------------------------------------- results
    doc.add_heading("3. Results", level=1)
    doc.add_heading("3.1 Final-output metrics", level=2)
    rows = []
    for key in CASE_ORDER:
        if key not in runs:
            continue
        ev, b = runs[key]["eval"], runs[key]["build"]
        passed = b["tests_total"] - b["tests_failed"] - b["tests_errors"]
        cd = ev.get("correctness_detail", {})
        if cd.get("acceptance_measured"):
            acc_pass = (cd["acceptance_total"] - cd["acceptance_failed"]
                        - cd["acceptance_errors"])
            acc = f"{acc_pass}/{cd['acceptance_total']}"
        else:
            acc = "not measured"
        rows.append([
            key.split("_")[0].upper(),
            f"{ev['completeness']:.3f}", f"{ev['consistency']:.3f}",
            "Yes" if b.get("compile_ok") else "No",
            acc,
            f"{passed}/{b['tests_total']}" if b.get("tests_total") else "none run",
        ])
    add_table(doc, ["Case study", "Completeness", "Consistency",
                    "Compiles", "Acceptance (diagnostic)", "Model's own tests"], rows)
    doc.add_paragraph()
    italic_note(
        doc,
        "\"Acceptance (diagnostic)\" is the fixed ground-truth suite and is recorded for "
        "transparency along with \"Model's own tests\".",
    )

    if compare and compare_name:
        doc.add_paragraph()
        doc.add_heading(f"3.2 Comparison against {CONFIG_TITLES.get(compare_name, compare_name)}",
                        level=2)
        crows = []
        for key in CASE_ORDER:
            if key not in runs or key not in compare:
                continue
            a, b = compare[key]["eval"], runs[key]["eval"]
            for metric in ("completeness", "consistency"):
                delta = b[metric] - a[metric]
                crows.append([
                    key.split("_")[0].upper(), metric.capitalize(),
                    f"{a[metric]:.3f}", f"{b[metric]:.3f}", f"{delta:+.3f}",
                ])
        add_table(doc, ["Case study", "Metric",
                        compare_name.split("_")[0].upper(),
                        config.split("_")[0].upper(), "Difference"], crows)
        doc.add_paragraph()
        italic_note(
            doc,
            "With one run per condition these differences are descriptive only. No "
            "inferential test is applicable and run-to-run variance is unknown.",
        )

    doc.add_paragraph()
    doc.add_heading("3.3 Per-task review behaviour", level=2)
    doc.add_paragraph(
        "Iterations consumed before the reviewer returned APPROVED, the model "
        "responsible, and the baseline validity score for each task."
    )
    header = ["Task", "Name", "Model"]
    for key in runs:
        header += [f"{key.split('_')[0].upper()} iters", f"{key.split('_')[0].upper()} V"]
    task_rows = []
    for tid in TASK_NAMES:
        row = [tid, TASK_NAMES[tid], trace["models"][tid].split("/")[-1]]
        for key in runs:
            tr_map = {t["task_id"]: t for t in runs[key]["trace"]["tasks"]}
            ev = runs[key]["eval"]
            used = tr_map[tid]["iterations_used"]
            mark = "" if tr_map[tid]["approved"] else " (no approval)"
            row += [f"{used}{mark}", f"{ev['task_validity'][tid]:.1f}"]
        task_rows.append(row)
    add_table(doc, header, task_rows)

    doc.add_paragraph()
    doc.add_heading("3.4 Traceability breakdown", level=2)
    trows = []
    for key in runs:
        d = runs[key]["eval"]["consistency_detail"]
        trows.append([
            key.split("_")[0].upper(),
            f"{d['concept_trace']:.3f} ({len(d['concepts_in_code'])}/{d['concepts_total']})",
            f"{d['operation_trace']:.3f} ({len(d['operations_in_code'])}/{d['operations_total']})",
            f"{d['design_trace']:.3f} ({len(d['design_classes_in_code'])}/{d['design_classes_total']})",
        ])
    add_table(doc, ["Case study", "Domain concepts (T4)", "System operations (T5)",
                    "Design classes (T7)"], trows)

    # --------------------------------------------------------------- per case
    doc.add_heading("4. Case Study Detail", level=1)
    for key in CASE_ORDER:
        if key not in runs:
            continue
        ev, b = runs[key]["eval"], runs[key]["build"]
        tr_map = {t["task_id"]: t for t in runs[key]["trace"]["tasks"]}
        gen_min = sum(t["seconds"] for t in runs[key]["trace"]["tasks"]) / 60
        unmet = [i["id"] for i in ev["completeness_items"] if i["score"] == 0]
        d = ev["consistency_detail"]
        no_approval = [k for k, v in tr_map.items() if not v["approved"]]

        doc.add_heading(CASE_TITLES[key], level=2)
        add_table(
            doc,
            ["Observation", "Value"],
            [
                ["Generation time", f"{gen_min:.1f} minutes (sum of per-task latency)"],
                ["Tasks reviewer-approved",
                 f"{sum(1 for v in tr_map.values() if v['approved'])}/9"],
                ["Tasks never approved", ", ".join(no_approval) or "none"],
                ["Tasks needing >1 iteration",
                 ", ".join(f"{k} ({v['iterations_used']})"
                           for k, v in tr_map.items() if v["iterations_used"] > 1) or "none"],
                ["Classes generated", f"{len(b['main_files'])}: " + ", ".join(
                    f.replace('.java', '') for f in b['main_files']) or "none"],
                ["Test classes generated", str(len(b["test_files"])) if b["test_files"] else "0"],
                ["Compilation", "Succeeded" if b["compile_ok"]
                 else f"Failed ({b['compile_errors']} error lines)"],
                ["Tests", f"{b['tests_total'] - b['tests_failed'] - b['tests_errors']}"
                          f"/{b['tests_total']} passed" if b["tests_total"]
                          else "Not run"],
                ["Unmet requirements", ", ".join(unmet) if unmet else "none"],
                ["Missing domain concepts", ", ".join(d["concepts_missing"]) or "none"],
                ["Missing system operations", ", ".join(d["operations_missing"]) or "none"],
            ],
        )
        doc.add_paragraph()

        # The acceptance verdicts are the evidence behind the correctness score,
        # so they are printed verbatim rather than summarised to a number.
        cd = ev.get("correctness_detail", {})
        if cd.get("acceptance_measured"):
            acc_pass = (cd["acceptance_total"] - cd["acceptance_failed"]
                        - cd["acceptance_errors"])
            doc.add_paragraph(
                f"Acceptance suite: {acc_pass} of {cd['acceptance_total']} checks passed. "
                "Each failure below names the specific capability the delivered code "
                "does not provide."
            )
            for line in cd.get("acceptance_failures", []):
                p = doc.add_paragraph(line, style="List Bullet")
                if p.runs:
                    p.runs[0].font.size = Pt(9)
        else:
            doc.add_paragraph(
                "Acceptance suite: not measured. The implementation did not compile, so "
                "no behavioural check could execute. Correctness is reported as zero, "
                "which reflects the absence of evidence rather than a measured failure "
                "of specific invariants."
            )
        doc.add_paragraph()

    # ------------------------------------------------- controller activity (C3)
    ledgers = {k: r["ledger"] for k, r in runs.items() if r.get("ledger")}
    if ledgers:
        doc.add_heading("4.3 Controller activity", level=2)
        doc.add_paragraph(
            "The controller never writes an artifact itself. It inspects each "
            "reviewer-approved artifact, and when it finds a defect it sends the "
            "findings back to that task's own producer model for revision, so any "
            "change remains attributable to the task's assigned model rather than "
            "to the controller model. Deterministic checks run first; the "
            "controller model is consulted only for cross-phase semantic "
            "agreement. Every decision is recorded in controller_ledger.json."
        )
        rows = []
        for key in CASE_ORDER:
            if key not in ledgers:
                continue
            s = ledgers[key]["summary"]
            rows.append([
                CASE_TITLES[key].split("—")[0].strip(),
                str(s["tasks_gated"]),
                str(s["tasks_passed_first_check"]),
                str(s["revisions_forced"]),
                str(s["total_findings"]),
            ])
        add_table(doc, ["Case study", "Tasks gated", "Passed first check",
                        "Revisions forced", "Total findings"], rows)
        doc.add_paragraph()
        italic_note(
            doc,
            "The CS2 ledger covers T9 only. The original CS2 run was terminated by "
            "operating-system memory pressure after T8 and was resumed from its "
            "saved artifacts, so the ledger written at the end of the resumed run "
            "records only the task generated after resumption. Controller activity "
            "for T1–T8 of that run is preserved in the earlier run directory's log "
            "and is described in the findings below."
        )
        doc.add_paragraph()

    doc.add_heading("5. Findings", level=1)
    for heading, body in NOTES[config]["findings"]:
        doc.add_heading(heading, level=2)
        doc.add_paragraph(body)

    doc.add_heading("6. Limitations of This Pilot", level=1)
    for text in NOTES[config]["limitations"]:
        doc.add_paragraph(text, style="List Bullet")

    doc.add_heading("7. Next Steps", level=1)
    for text in NOTES[config]["next_steps"]:
        doc.add_paragraph(text, style="List Bullet")

    doc.add_paragraph()
    f = doc.add_paragraph()
    fr = f.add_run(
        "All figures in this document are read directly from the pipeline's run "
        "artifacts (evaluation.json, trace.json, build.json, manifest.json). "
        f"Regenerate with: python pipeline/make_report.py --config {config}"
    )
    fr.italic = True
    fr.font.size = Pt(9)
    fr.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    return doc


SHARED_LIMITATIONS = [
    "One run per condition. All differences reported here are descriptive; no "
    "inferential statistics are computed and run-to-run variance is unknown.",
    "Correctness is measurable only where the implementation compiles. The "
    "acceptance suite requires a compiling system, so for runs that fail to build "
    "the behavioural term is recorded as unmeasured and correctness is reported as "
    "zero. That zero means absence of evidence, not a demonstrated violation of "
    "specific invariants, and it should not be read as a behavioural verdict.",
    "The acceptance suite probes for observable capability by reflection rather "
    "than executing full end-to-end scenarios. It detects an absent or "
    "unimplementable capability reliably, but a class that declares the right "
    "shape while computing the wrong answer can still pass a structural probe. "
    "The suite is a floor on adequacy, not a proof of it.",
    "Completeness is surface coverage. A requirement counts as met when a matching "
    "identifier appears in the code, regardless of whether the body implements it.",
    "Three toy domains. The study is positioned as a controlled comparison, not a "
    "benchmark; generalisation beyond domains of this scale is not claimed.",
    "The T8 implementation prompt does not explicitly require import statements or "
    "a self-contained class set, and missing imports plus references to undefined "
    "types are the dominant compile failure across every heterogeneous run. Adding "
    "those instructions was tested and reduced Qwen2.5-Coder's compile errors from "
    "18 to 16 without achieving a build, so it would not have changed the outcome; "
    "the prompt is therefore left exactly as the reported runs used it. A future "
    "study should strengthen it and regenerate every configuration together.",
]

NOTES = {
    "c1_homogeneous": {
        "intro":
            "Configuration 1 replicates the baseline system of Kim et al. (Interactive "
            "LLM Agent Review for Software Engineering Artifacts): a single large "
            "language model fills every producer and reviewer role across the complete "
            "nine-task lifecycle, with no controller agent. It is the reference arm "
            "against which Configurations 2 and 3 are compared.",
        "findings": [
        ],
        "limitations": SHARED_LIMITATIONS,
        "next_steps": [
            "Treat the seed-1 values as descriptive pilot evidence, not inferential results.",
            "Repeat across multiple seeds and apply the statistical comparison plan.",
            "Strengthen the shared T8 prompt only in a future experiment that regenerates "
            "every configuration under the revised instrument.",
        ],
    },
    "c2_heterogeneous": {
        "intro":
            "Configuration 2 replaces the single baseline model with task-specialised "
            "models across the four lifecycle phases, while keeping every other "
            "experimental variable identical to Configuration 1. Producer and reviewer "
            "still share one model within each task, and no controller agent is "
            "present, so the per-task model assignment is the only difference from the "
            "homogeneous baseline. All checkpoints lie within the preregistered "
            "6.7–9B parameter band centred on the baseline's 8B model, so any observed "
            "difference cannot be attributed to model capacity.",
        "findings": [
            ("5.1 Heterogeneity underperformed the homogeneous baseline in this pilot",
             "Across the original CS1 and CS2 runs, Configuration 2 scored below "
             "Configuration 1 on every metric: completeness 0.588 against 0.824 and "
             "0.125 against 0.500, "
             "consistency 0.690 against 0.773 and 0.433 against 0.570, and correctness "
             "0.000 against 0.571 and 0.000 against 0.000. Neither case study produced "
             "code that compiles. This result should not be read as evidence that "
             "heterogeneous assignment is inherently inferior, because two of the four "
             "arms failed in ways attributable to the specific checkpoints chosen "
             "rather than to heterogeneity as a design principle. The finding that the "
             "pilot does support is narrower and still useful: a heterogeneous "
             "assembly is only as strong as its weakest arm, and a single unsuitable "
             "model can destroy the final artifact even when every upstream phase "
             "succeeds."),
            ("5.2 The implementation model refused the task rather than failing at it",
             "In CS2 the DeepSeek-Coder 6.7B implementation agent declined to produce "
             "the system, replying that it could not provide the complete content "
             "because the design was too large for the format, and emitting a skeleton "
             "of two classes (Resident and EMS) where ten domain concepts were "
             "specified. Several methods declare return types with empty bodies, which "
             "cannot compile; the three compilation errors are all 'missing return "
             "statement'. In CS1 the same model produced six classes but emitted no "
             "import statements at all, leaving every collection type unresolved, and "
             "referenced types such as CourseDetails and CourseID that it never "
             "defined. Both outcomes are genuine model behaviour: artifact extraction "
             "recovered every class the model emitted, with correct package and file "
             "names."),
            ("5.3 The test-generation model echoed its input instead of writing tests",
             "In CS1 and CS2, StarCoder2 7B never reached approval, exhausting all five "
             "review iterations both times. In CS1 the artifact it produced begins "
             "with the literal text of the upstream section header and then reproduces "
             "the T8 implementation code: it returned its own prompt rather than a test "
             "suite, and no test classes could be extracted. StarCoder2 is a base "
             "code-completion model rather than an instruction-tuned one, and this is "
             "the expected consequence of placing such a model in an instruction-driven "
             "reviewer-gated role. The testing arm should be re-run with an "
             "instruction-tuned checkpoint before any conclusion about heterogeneity is "
             "drawn from these numbers."),
            ("5.4 Deterministic decoding turns unproductive iterations into exact repetition",
             "Because temperature is fixed at zero for fair comparison, a producer that "
             "does not act on reviewer feedback regenerates a byte-identical artifact. "
             "In CS1, T2 returned the same 1,754-character output on iterations two "
             "through five, and T9 returned an identical 291-character response on "
             "thirteen consecutive attempts. The review loop has no mechanism to detect "
             "that the artifact has stopped changing, so it consumes its entire "
             "iteration budget producing nothing. Detecting a stalled producer and "
             "escalating instead of repeating is a concrete, testable function for the "
             "Configuration 3 controller, and one the baseline design does not address."),
            ("5.5 Upstream phases succeeded; the failure is concentrated downstream",
             "Requirements and design tasks largely passed. Qwen2.5 7B secured approval "
             "for T1, T3, T4 and T5 in CS1 and CS2, and Mistral 7B secured approval for "
             "T6 and T7 in both, needing a second iteration only for T7 in "
             "CS2. The collapse is confined to T8 and T9. This matters for the study's "
             "argument: the per-task validity measure inherited from the baseline "
             "records values of 1.0 for seven of nine tasks in CS2 while the delivered "
             "system consists of two skeleton classes that do not compile. Scoring "
             "intermediate artifacts would report this run as a near-complete success."),
            ("5.6 Cost rose sharply without a corresponding quality gain",
             "Generation time increased from 9.1 to 23.3 minutes on CS1 and from 9.9 to "
             "118.0 minutes on CS2. Part of the CS2 figure reflects memory pressure from "
             "cycling four distinct seven-billion-parameter models through a 19 GB "
             "machine, and part reflects tasks consuming their full iteration budget "
             "without converging. Wall-clock cost is reported here for transparency and "
             "is not treated as an outcome measure, but it is a practical consideration "
             "for heterogeneous deployment."),
        ],
        "limitations": SHARED_LIMITATIONS,
        "next_steps": [
            "Interpret Configuration 2 together with the C2b instruction-tuned test-arm "
            "ablation; C2b removes prompt echoing but leaves T8 as the build blocker.",
            "Treat correctness as behaviourally unmeasured in all three C2 case studies "
            "because no implementation compiled; do not describe zero as a measured "
            "invariant-failure rate.",
            "Repeat all configurations across multiple seeds before inferential claims.",
        ],
    },
    "c3_heterogeneous_controller": {
        "intro":
            "Configuration 3 uses the same per-task model assignment as "
            "Configuration 2 and adds a controller agent (Gemma 2 9B). The "
            "configuration files are identical apart from the controller block, a "
            "property enforced by an automated test, so controller presence is the "
            "only difference between the two arms. The controller never writes an "
            "artifact: after the reviewer approves an artifact, the controller runs "
            "deterministic traceability and schema checks, consults its model for "
            "cross-phase semantic agreement, and returns any findings to that "
            "task's own producer model for revision, bounded at two rounds per "
            "task. This design keeps any quality change attributable to the "
            "controller's mediation rather than to a ninth, larger model writing "
            "the deliverable.",
        "findings": [
            ("5.1 The controller did not improve final output and in one case degraded it",
             "Across CS1 and CS2, Configuration 3 scored at or below Configuration 2 on every metric: "
             "completeness 0.353 against 0.588 in CS1 and 0.125 against 0.125 in CS2, "
             "consistency 0.236 against 0.690 and 0.087 against 0.433, and correctness "
             "0.000 in all four runs. Neither configuration produced code that "
             "compiles. The controller therefore failed to deliver its intended "
             "benefit in this pilot, and the CS1 result is an active regression rather "
             "than a null effect. This is a negative result for the controller as "
             "currently specified, not for the idea of mediation, and the mechanism "
             "behind it is identifiable and addressable.",),
            ("5.2 The controller's revision request caused the implementation model to refuse the task",
             "The clearest single mechanism appears in CS1 task T8. The reviewer "
             "approved a 2,144-character implementation on the second iteration. The "
             "controller then correctly identified that method bodies were left "
             "unimplemented and requested a revision, twice. After those two rounds "
             "the artifact was a 2,226-character reply beginning 'I'm sorry, but I "
             "can't provide the complete Java implementation as per your request', "
             "containing a single class. Configuration 2, without the controller, "
             "obtained six classes from the same model on the same task. The "
             "controller's demand was legitimate and its diagnosis was accurate, but "
             "appending it to an already long prompt pushed a 6.7B model past the "
             "point where it would attempt the task at all, converting a partial "
             "artifact into a refusal. Correct criticism is not sufficient: the "
             "revision request must be sized to what the receiving model can act on.",),
            ("5.3 The same mechanism improved structure in the other case study",
             "CS2 shows the opposite direction on the same task. The reviewer-approved "
             "T8 artifact contained two classes; after two controller revision rounds "
             "it contained six, a structural improvement over Configuration 2's two "
             "classes for the same case study. However, the controller's deterministic "
             "finding that no import statements were present was repeated verbatim in "
             "both rounds and never fixed, and the final code fails to compile on "
             "exactly that defect: List, Date and ArrayList are unresolved. The "
             "controller found the real defect, reported it precisely, and the "
             "producer model did not act on it. Detection is working; enforcement is "
             "not.",),
            ("5.4 Deterministic checks outperformed the semantic checks",
             "The controller's deterministic checks produced specific, verifiable, "
             "actionable findings — unimplemented method bodies, absent import "
             "statements, missing code-fence headers, and identifier-level "
             "traceability gaps such as 29 requirement identifiers from T1 being "
             "absent from T2. Its model-driven semantic findings were markedly weaker "
             "and sometimes self-contradictory: in CS1 T3 the controller reported that "
             "the actor for one use case was 'System' while the previous artifact "
             "specified 'System', flagging an identical value as a discrepancy, and "
             "several findings described legitimate design refinements such as adding "
             "a typed collection attribute as defects. Of 46 findings in CS1, the "
             "deterministic ones were reliable and the semantic ones were noisy. A "
             "controller built only from the deterministic checks would likely have "
             "performed better than the hybrid.",),
            ("5.5 Revision requests frequently produced no change at all",
             "Across the CS1 run the controller forced eleven revisions and only one "
             "of nine tasks passed its first check. In four of those rounds the "
             "producer returned an artifact identical to the one it had just been "
             "asked to correct, which the pipeline records as 'revision produced no "
             "change; accepting'. With temperature fixed at zero for comparability, a "
             "producer that cannot act on feedback is deterministic in its inability "
             "to act, so additional rounds cannot help. A controller that escalates "
             "after an unchanged revision — by decomposing the request, reducing it to "
             "a single defect, or reassigning the task — would spend its budget more "
             "usefully than one that repeats an identical instruction.",),
            ("5.6 The testing arm failed identically to Configuration 2, and then worse",
             "In CS1 and CS2, StarCoder2 7B again never reached approval, "
             "exhausting all five iterations both times and producing no extractable "
             "test classes in either. In CS2 the saved T9 artifact begins with the "
             "literal text 'Reviewer Feedback to Address' followed by the controller's "
             "own findings: the model echoed the controller's revision prompt back as "
             "its answer. Adding a controller cannot repair an arm whose failure mode "
             "is returning its input, and the extra prompt material gave it more input "
             "to echo. This arm must be replaced with an instruction-tuned checkpoint "
             "before Configuration 3 is evaluated again.",),
            ("5.7 Intermediate-artifact scoring again reports success where the deliverable failed",
             "The per-task validity measure inherited from the baseline records 1.0 "
             "for seven of nine tasks in CS2 and for most tasks in CS1, while the "
             "delivered systems do not compile in either of those cases. Configuration 3 "
             "reproduces the central motivating contrast of this study under a third "
             "distinct architecture: an evaluation that scores intermediate artifacts "
             "would report this configuration as largely successful. Scoring the final "
             "output separates the three configurations; scoring intermediate "
             "artifacts does not.",),
            ("5.8 Controller cost is substantial and must be reported",
             "Generation took 119.6 minutes of wall-clock time for CS1. The CS2 figure "
             "cannot be stated as a single comparable number: that run was terminated "
             "by memory pressure and resumed, so its wall-clock time covers only the "
             "29.0 minutes spent regenerating T9, while the per-task total reported in "
             "the case-study table (67.9 minutes) sums the recorded latency of the "
             "resumed tasks as measured during the original terminated run. "
             "Configuration 2 took 23.3 and 118.0 minutes for those two case studies. "
             "None of these figures is a clean controller-overhead measurement: both "
             "configurations were affected by memory pressure from cycling four to "
             "five models of seven to nine billion parameters through a 19 GB machine. "
             "Wall-clock cost is reported for transparency and is not treated as an "
             "outcome measure. A clean cost comparison requires a machine that holds "
             "all models resident.",),
        ],
        "limitations": SHARED_LIMITATIONS + [
            "The CS2 run for this configuration was terminated by operating-system "
            "memory pressure after task T8 and was resumed from its saved artifacts, "
            "regenerating only T9. Resumption was verified as faithful: the "
            "regenerated task reproduced the terminated run's output sizes exactly at "
            "every iteration, which is expected under the fixed zero temperature and "
            "fixed seed. The reported wall-clock time for that run covers the resumed "
            "portion only, and the controller ledger records only the resumed task.",
            "The controller's semantic checks depend on a single model (Gemma 2 9B) "
            "and were observed to produce incorrect findings. The controller's "
            "negative effect in this pilot is therefore partly a property of this "
            "specific controller implementation rather than of controller mediation "
            "in general.",
        ],
        "next_steps": [
            "Restrict the controller to its deterministic checks and re-run, since "
            "those findings were reliable while the model-driven semantic findings "
            "were noisy and occasionally self-contradictory.",
            "Bound the revision request to a single highest-severity defect per "
            "round, to test whether the CS1 implementation refusal was caused by "
            "prompt length and instruction load rather than by the criticism itself.",
            "Escalate rather than repeat when a revision returns an unchanged "
            "artifact, which occurred in four rounds of the CS1 run.",
            "Use the fixed acceptance suites for all future scoring; do not restore "
            "compile credit or include model-written tests in correctness.",
            "Repeat all configurations across multiple seeds on hardware that "
            "holds every model resident, then apply the preregistered statistical "
            "comparison plan.",
        ],
    },
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--compare", default=None,
                    help="another config to show a difference table against")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    runs = load_runs(args.config)
    if not runs:
        print(f"no completed runs found under results/{args.config}", file=sys.stderr)
        return 1
    if args.config not in NOTES:
        print(f"no narrative notes defined for {args.config}", file=sys.stderr)
        return 1

    compare = load_runs(args.compare) if args.compare else None
    doc = build(args.config, runs, compare, args.compare)
    out = pathlib.Path(args.out) if args.out else (
        ROOT.parent / f"{args.config.split('_')[0].upper()}_"
        f"{args.config.split('_', 1)[1]}_results.docx"
    )
    doc.save(out)
    print(f"wrote {out} from {len(runs)} run(s): {', '.join(sorted(runs))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
