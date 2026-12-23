"""Step D: final failure-mode counts (event level and worst-10 level).

Event = one (run, task) where the controller raised >=1 finding (C3/C4, T2-T6).
Definitions are mechanical so counts are reproducible; see REPORT.md.
"""
import json, pathlib, re, sys
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "pipeline"))
import analyze as A  # noqa: E402
from maspipe.validators import strip_thought_block  # noqa: E402

FOREIGN = re.compile(r"\b(Course|Student|Registration|registerForCourse|Enrollment)\b")  # CS1 template vocabulary
P = json.load(open(HERE / "paired_and_events.json"))
T = json.load(open(HERE / "task_level.json"))
FD = json.load(open(HERE / "first_divergence.json"))
get = lambda c, k, t: next(r for r in T if r["config"] == c and r["case"] == k and r["task"] == t)
CFGN = {"C3": "c3_heterogeneous_controller", "C4": "c4_homogeneous_controller", "C1": "c1_homogeneous", "C2": "c2_heterogeneous"}

MODES = [
    "M1 bad decomposition/delegation",
    "M2 information loss (truncated view <=8000 chars and/or measured shrink/coverage loss)",
    "M3 controller overrides reviewed output (revision never re-reviewed)",
    "M4 conflicting/redundant instructions (unsatisfiable ID demand; same finding repeated)",
    "M5 role confusion",
    "M6 controller model weaker than workers",
    "M7 terminology/interface mismatch T4->T5 (design classes missing in code)",
    "M8 context overflow / timeout / token cutoff (controller-induced call)",
    "M9 controller ends task early",
    "M10 error propagation from earlier task",
    "N1 off-domain template contamination introduced by controller-forced revision",
    "N2 run-to-run nondeterminism before any controller action",
    "N3 controller finding unsupported by upstream artifact",
]

events = []
for e in P["events"]:
    c, k, t = e["config"], e["case"], e["task"]
    r = get(c, k, t)
    rd = A.run_dir(A.RES, CFGN[c], k); cs = A.calls(rd)
    pre = A.pre_controller_artifact(cs, t) or ""
    fin = (rd / "artifacts" / A.SIX_STEP_TASKS[t].artifact_filename).read_text()
    rev_cut = any((x.get("usage") or {}).get("completion_tokens", 0) >= 4096 for x in cs
                  if x["task_id"] == t and x["actor"] in ("producer_controller_revision", "controller"))
    led = [x for x in json.load(open(rd / "controller_ledger.json"))["interventions"] if x["task_id"] == t]
    resolved = led[-1]["passed"]
    m = set()
    if r["changed_by_controller"] and (r["controller_saw_truncated"] or len(fin) < 0.9 * len(pre)
                                       or (r["gt_concepts"] + r["gt_ops"]) < (r["pre_gt_concepts"] + r["pre_gt_ops"]) - 1e-9):
        m.add(MODES[1])
    if r["changed_by_controller"] and not r["re_reviewed_after_revision"]:
        m.add(MODES[2])
    if any(x.startswith("conflicting") or x.startswith("redundant") for x in e["modes"]):
        m.add(MODES[3])
    if rev_cut:
        m.add(MODES[7])
    if len(FOREIGN.findall(fin)) > len(FOREIGN.findall(pre)) and k != "cs1_ucras":
        m.add(MODES[10])
    if e["unsupported"] or "controller_enforces_upstream_error/prompt_leak" in e["modes"]:
        m.add(MODES[12])
    events.append(dict(config=c, case=k, task=t, resolved=resolved, foreign_pre=len(FOREIGN.findall(pre)),
                       foreign_post=len(FOREIGN.findall(fin)), modes=sorted(m)))

# worst-10 paired task cases from step B, with run-level modes added
worst = sorted(P["B"], key=lambda x: x["delta_gt"])[:10]
W = []
for w in worst:
    ctl = w["pair"].split("-")[0]; k, t = w["case"], w["task"]
    m = set()
    ev = next((e for e in events if e["config"] == ctl and e["case"] == k and e["task"] == t), None)
    if ev:
        m |= set(ev["modes"])
    # upstream controller events in same run that changed artifacts -> propagation
    up = [e for e in events if e["config"] == ctl and e["case"] == k and e["task"] < t and
          get(ctl, k, e["task"])["changed_by_controller"]]
    if up:
        m.add(MODES[9])
    if w["noise_from_T1"]:
        m.add(MODES[11])
    if t in ("T4", "T5"):
        dt = next(d for d in P["design_trace"] if d["config"] == ctl and d["case"] == k)
        if dt["design_trace"] < 1:
            m.add(MODES[6])
    W.append(dict(**w, modes=sorted(m)))

cnt_events = {c: Counter(x for e in events if e["config"] == c for x in e["modes"]) for c in ["C3", "C4"]}
cnt_worst = {p: Counter(x for w in W if w["pair"] == p for x in w["modes"]) for p in ["C3-C2", "C4-C1"]}
out = dict(modes=MODES, events=events, worst10=W,
           counts_events={c: {m: cnt_events[c].get(m, 0) for m in MODES} for c in cnt_events},
           counts_worst10={p: {m: cnt_worst[p].get(m, 0) for m in MODES} for p in cnt_worst},
           n_events={c: sum(1 for e in events if e["config"] == c) for c in ["C3", "C4"]},
           resolved={c: sum(1 for e in events if e["config"] == c and e["resolved"]) for c in ["C3", "C4"]},
           resolved_tasks=[(e["config"], e["case"], e["task"]) for e in events if e["resolved"]])
json.dump(out, open(HERE / "failure_modes.json", "w"), indent=2)
print("n events", out["n_events"], "resolved", out["resolved"], out["resolved_tasks"])
for m in MODES:
    print(f"{m[:70]:72s} C3={cnt_events['C3'].get(m,0):2d} C4={cnt_events['C4'].get(m,0):2d} | worst10 C3-C2={cnt_worst['C3-C2'].get(m,0)} C4-C1={cnt_worst['C4-C1'].get(m,0)}")
for w in W:
    print(w["pair"], w["case"], w["task"], w["delta_gt"], [x.split(" ")[0] for x in w["modes"]])
for e in events:
    print(e["config"], e["case"], e["task"], "foreign", e["foreign_pre"], "->", e["foreign_post"], "resolved", e["resolved"])
