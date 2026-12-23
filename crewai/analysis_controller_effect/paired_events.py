"""Step B (paired task comparison) + Step C/D inputs (failure-mode tagging).

Per-task proxy (no final metric exists for T1-T4): ground-truth coverage of the
artifact = mean(concept coverage, operation coverage) using the evaluator's own
name/alias lists. Requires analyze.py outputs.
"""
import json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from maspipe.tasks import SIX_STEP_TASKS  # noqa: E402

T = json.load(open(HERE / "task_level.json"))
FD = json.load(open(HERE / "first_divergence.json"))
CF = json.load(open(HERE / "counterfactual_t5.json"))
R = ROOT / "results_crewai"
CFG = {"C1": "c1_homogeneous", "C2": "c2_heterogeneous", "C3": "c3_heterogeneous_controller", "C4": "c4_homogeneous_controller"}
get = lambda c, k, t: next(r for r in T if r["config"] == c and r["case"] == k and r["task"] == t)
gt = lambda r: (r["gt_concepts"] + r["gt_ops"]) / 2


def rd(cfg, c):
    return sorted(p for p in (R / CFG[cfg] / c).glob("seed1-*") if (p / "evaluation.json").exists())[-1]


def art(cfg, c, t):
    return (rd(cfg, c) / "artifacts" / SIX_STEP_TASKS[t].artifact_filename).read_text()


# ---- B: paired task deltas
B = []
for base, ctl in [("C2", "C3"), ("C1", "C4")]:
    for k in ["cs1_ucras", "cs2_shems", "cs4_ckms"]:
        noise = FD[f"{base}vs{ctl}/{k}"]["kind"] == "same_request_diff_response"
        for t in ["T1", "T2", "T3", "T4", "T5", "T6"]:
            a, b = get(base, k, t), get(ctl, k, t)
            B.append(dict(pair=f"{ctl}-{base}", case=k, task=t, gt_without=round(gt(a), 3), gt_with=round(gt(b), 3),
                          delta_gt=round(100 * (gt(b) - gt(a)), 1), chars_without=a["chars"], chars_with=b["chars"],
                          controller_changed=b.get("changed_by_controller"), noise_from_T1=noise))
# design-trace detail (T4 classes vs T5 code)
DT = []
for c in ["C1", "C2", "C3", "C4"]:
    for k in ["cs1_ucras", "cs2_shems", "cs4_ckms"]:
        ev = json.load(open(rd(c, k) / "evaluation.json"))["consistency_detail"]
        DT.append(dict(config=c, case=k, t4_classes=ev["design_classes_total"], in_code=len(ev["design_classes_in_code"]),
                       missing=ev["design_classes_missing"], design_trace=ev["design_trace"]))

# ---- C/D: tag every controller event (C3/C4, T2-T6) with failure modes
IDREQ = {"T2": "FR/NFR", "T3": "UC"}  # IDs demanded that the task template does not ask for
EV = []
for c in ["C3", "C4"]:
    for k in ["cs1_ucras", "cs2_shems", "cs4_ckms"]:
        led = json.load(open(rd(c, k) / "controller_ledger.json"))["interventions"]
        for t in ["T2", "T3", "T4", "T5", "T6"]:
            r = get(c, k, t); L = [e for e in led if e["task_id"] == t]
            if not L or L[0]["passed"]:
                continue
            up = art(c, k, SIX_STEP_TASKS[t].upstream[0]) if SIX_STEP_TASKS[t].upstream else ""
            sem = r["sem_findings"]
            # hallucinated semantic finding: none of its CamelCase/dotted identifiers occur in the upstream artifact
            def ids(f):
                return set(re.findall(r"`?([A-Z][A-Za-z0-9]+(?:\.[a-zA-Z][A-Za-z0-9]*)?)`?", f)) - {"The", "UML", "UC", "Java", "INCONSISTENT"}
            unsupported = [f for f in sem if ids(f) and not any(i.split(".")[-1].lower() in up.lower() for i in ids(f))]
            leaked = [f for f in sem if re.search(r"Course|registerFor|Student|Registration", f) and k != "cs1_ucras"]
            repeated = len(L) >= 2 and L[0]["findings"] and L[1]["findings"] and \
                [x[:60] for x in L[0]["findings"]] == [x[:60] for x in L[1]["findings"]]
            shrink = r["chars"] < 0.9 * r["pre_chars"]
            cov_loss = gt(r) < (r["pre_gt_concepts"] + r["pre_gt_ops"]) / 2 - 1e-9
            fm = []
            if r["changed_by_controller"] and (r["controller_saw_truncated"] or shrink or cov_loss):
                fm.append("info_loss")
            if r["changed_by_controller"]:
                fm.append("unreviewed_override" + ("_of_approved" if r["approved"] else "_of_fallback"))
            if any(f"element(s) from" in f for f in r["det_findings"]) and t in IDREQ:
                fm.append("conflicting_instruction(ID demand not in task template)")
            if repeated:
                fm.append("redundant_repeat(finding unchanged after revision)")
            if unsupported:
                fm.append("controller_unsupported_finding")
            if leaked:
                fm.append("controller_enforces_upstream_error/prompt_leak")
            if r["cutoffs"]:
                fm.append("token_cutoff")
            if r["revised_rounds"] and not r["changed_by_controller"]:
                fm.append("churn(no net change after revision)")
            EV.append(dict(config=c, case=k, task=t, approved=r["approved"], pre_chars=r["pre_chars"], chars=r["chars"],
                           truncated_view=r["controller_saw_truncated"], changed=r["changed_by_controller"],
                           gt_pre=round((r["pre_gt_concepts"] + r["pre_gt_ops"]) / 2, 3), gt_post=round(gt(r), 3),
                           det=[f[:120] for f in r["det_findings"]][:2], sem=[f[:140] for f in sem][:3],
                           unsupported=[f[:140] for f in unsupported], modes=fm))

json.dump(dict(B=B, design_trace=DT, events=EV), open(HERE / "paired_and_events.json", "w"), indent=2)
print("B worst 12:")
for x in sorted(B, key=lambda x: x["delta_gt"])[:12]:
    print(" ", x)
print("B best 6:")
for x in sorted(B, key=lambda x: -x["delta_gt"])[:6]:
    print(" ", x)
print("design trace:")
for d in DT:
    print(" ", d["config"], d["case"], d["t4_classes"], d["in_code"], d["design_trace"], d["missing"][:8])
print("events:", len(EV))
for e in EV:
    print(" ", e["config"], e["case"], e["task"], e["pre_chars"], "->", e["chars"], e["gt_pre"], "->", e["gt_post"], e["modes"], e["unsupported"][:1])
