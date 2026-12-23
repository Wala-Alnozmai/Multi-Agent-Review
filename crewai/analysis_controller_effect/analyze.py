"""Controller-effect analysis over the frozen CrewAI batch (read-only).

Run:  .venv-crewai/bin/python -I analysis_controller_effect/analyze.py
Writes JSON/CSV next to this file. Never modifies results_crewai/.
"""
from __future__ import annotations

import csv, hashlib, itertools, json, math, pathlib, re, statistics, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
from maspipe.config import load_case_study  # noqa: E402
from maspipe.javabuild import extract_java  # noqa: E402
from maspipe.evaluate import evaluate_completeness, evaluate_consistency  # noqa: E402
from maspipe.tasks import SIX_STEP_TASKS, SIX_STEP_ORDER  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent
RES = ROOT / "results_crewai"
HERMES = ROOT.parent / "controlleragent-hermes" / "results_hermes"
CONFIGS = ["c1_homogeneous", "c2_heterogeneous", "c3_heterogeneous_controller", "c4_homogeneous_controller"]
SHORT = dict(zip(CONFIGS, ["C1", "C2", "C3", "C4"]))
CASES = ["cs1_ucras", "cs2_shems", "cs4_ckms"]
PAIRS = [("c2_heterogeneous", "c3_heterogeneous_controller"), ("c1_homogeneous", "c4_homogeneous_controller")]
T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365}
MAXTOK = 4096
sha = lambda s: hashlib.sha256(s.encode()).hexdigest()[:12]


def run_dir(root, cfg, case):
    runs = sorted((root / cfg / case).glob("seed1-*"))
    runs = [r for r in runs if (r / "evaluation.json").exists()]
    return runs[-1] if runs else None


def calls(rd):
    p = rd / "model_calls.jsonl"
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def user_msg(c):
    return next((m["content"] for m in c["request"]["messages"] if m["role"] == "user"), "")


def pre_controller_artifact(cs, task_id):
    """Full reviewed artifact handed to the controller.

    The controller prompt embeds only artifact[:8000]; recover the full text by
    matching that prefix against this task's producer outputs (latest match).
    """
    from maspipe.validators import strip_thought_block
    name = SIX_STEP_TASKS[task_id].name
    for c in cs:
        if c["task_id"] == task_id and c["actor"] == "controller":
            u = user_msg(c)
            m = re.search(r"### Newly produced " + re.escape(name) + r"\n(.*)\n\nIf the new artifact is consistent", u, re.S)
            if m:
                shown = m.group(1)
                prods = [strip_thought_block(p["response_content"] or "") for p in cs
                         if p["task_id"] == task_id and p["actor"] == "producer"]
                full = [p for p in prods if p[:8000] == shown]
                return full[-1] if full else shown
    return None


def gt_cov(case, text):
    low = text.lower()
    con = [c["name"] for c in case.concepts if any(a.lower() in low for a in [c["name"], *c.get("aliases", [])])]
    ops = [o["name"] for o in case.operations if any(a.lower() in low for a in [o["name"], *o.get("aliases", [])])]
    return len(con) / max(1, len(case.concepts)), len(ops) / max(1, len(case.operations))


def code_of(art, pkg):
    return "\n\n".join(f.source for f in extract_java(art, pkg) if not f.is_test)


def stats(xs):
    n = len(xs); m = statistics.mean(xs)
    sd = statistics.stdev(xs) if n > 1 else 0.0
    h = T975.get(n - 1, 1.96) * sd / math.sqrt(n) if n > 1 else float("nan")
    return dict(n=n, mean=m, sd=sd, ci_lo=m - h, ci_hi=m + h)


def signflip_p(d):
    """Exact two-sided paired sign-flip permutation p-value."""
    obs = abs(sum(d)); k = 0; tot = 0
    for s in itertools.product([1, -1], repeat=len(d)):
        tot += 1; k += abs(sum(a * b for a, b in zip(s, d))) >= obs - 1e-12
    return k / tot


def main():
    rows, tasks_rows, ctrl_rows = [], [], []
    for cfg in CONFIGS:
        for ck in CASES:
            rd = run_dir(RES, cfg, ck); case = load_case_study(ck); pkg = case.ground_truth.get("java_package", "app")
            ev = json.loads((rd / "evaluation.json").read_text()); b = json.loads((rd / "build.json").read_text())
            tr = json.loads((rd / "trace.json").read_text()); cs = calls(rd)
            ledger = json.loads((rd / "controller_ledger.json").read_text()) if (rd / "controller_ledger.json").exists() else None
            orch = json.loads((rd / "orchestrator_report.json").read_text()) if (rd / "orchestrator_report.json").exists() else None
            d = ev["consistency_detail"]
            rows.append(dict(config=SHORT[cfg], case=ck, run=rd.name, completeness=ev["completeness"], consistency=ev["consistency"],
                             concept_trace=d["concept_trace"], operation_trace=d["operation_trace"], design_trace=d["design_trace"],
                             design_classes_total=d["design_classes_total"], main_files=len(b.get("main_files", [])),
                             compile_ok=b.get("compile_ok"), calls=len(cs),
                             cutoffs=sum(1 for c in cs if (c.get("usage") or {}).get("completion_tokens", 0) >= MAXTOK),
                             max_prompt_tokens=max((c.get("usage") or {}).get("prompt_tokens", 0) for c in cs),
                             errors=sum(1 for c in cs if c.get("error")),
                             orch_failed=[v["task_id"] for v in orch["validations"] if v["status"] == "failed"] if orch else None,
                             orch_stopped=None))
            arts = {t: (rd / "artifacts" / SIX_STEP_TASKS[t].artifact_filename).read_text() for t in SIX_STEP_ORDER}
            recs = {t["task_id"]: t for t in tr["tasks"]}
            for t in SIX_STEP_ORDER:
                tc = [c for c in cs if c["task_id"] == t]
                by = lambda a: [c for c in tc if c["actor"] == a]
                pre = pre_controller_artifact(cs, t) if ledger else None
                if ledger and pre is None:
                    pre = arts[t]  # T1: no semantic call; round-1 pass means no revision
                led = [e for e in (ledger or {}).get("interventions", []) if e["task_id"] == t]
                cc, oc = gt_cov(case, arts[t])
                row = dict(config=SHORT[cfg], case=ck, task=t, model=recs[t]["model"], approved=recs[t]["approved"],
                           fallback=recs[t]["fallback_used"], iters=recs[t]["iterations_used"], chars=len(arts[t]), sha=sha(arts[t]),
                           producer_calls=len(by("producer")), reviewer_calls=len(by("reviewer")),
                           controller_calls=len(by("controller")), revision_calls=len(by("producer_controller_revision")),
                           cutoffs=sum(1 for c in tc if (c.get("usage") or {}).get("completion_tokens", 0) >= MAXTOK),
                           cutoff_actors=sorted({c["actor"] for c in tc if (c.get("usage") or {}).get("completion_tokens", 0) >= MAXTOK}),
                           max_prompt_tokens=max([(c.get("usage") or {}).get("prompt_tokens", 0) for c in tc] or [0]),
                           gt_concepts=round(cc, 4), gt_ops=round(oc, 4))
                if ledger:
                    pc, po = gt_cov(case, pre)
                    row.update(pre_sha=sha(pre), pre_chars=len(pre), controller_saw_truncated=len(pre) > 8000,
                               revision_input_truncated=any(len(user_msg(c)) and "### Current artifact to correct" in user_msg(c)
                                                            and len(pre) > 8000 for c in by("producer_controller_revision")),
                               changed_by_controller=sha(pre) != sha(arts[t]), pre_gt_concepts=round(pc, 4), pre_gt_ops=round(po, 4),
                               rounds=len(led), revised_rounds=sum(e["revised"] for e in led),
                               det_findings=[f for e in led for f in e["deterministic_findings"]],
                               sem_findings=[f for e in led for f in e["semantic_findings"]],
                               passed_first=bool(led and led[0]["passed"]))
                    # Did the revised artifact get re-reviewed? (reviewer call after first revision call)
                    seqs = [(c["seq"], c["actor"]) for c in tc]
                    first_rev = next((s for s, a in seqs if a == "producer_controller_revision"), None)
                    row["re_reviewed_after_revision"] = bool(first_rev and any(a == "reviewer" and s > first_rev for s, a in seqs))
                    # Controller-call verdicts
                    row["controller_verdicts"] = [c["response_content"].strip()[:160] for c in by("controller")]
                tasks_rows.append(row)
            # Counterfactual: score the T5 code the reviewer accepted, before controller revision
            if ledger:
                pre5 = pre_controller_artifact(cs, "T5"); pre4 = pre_controller_artifact(cs, "T4")
                for label, t4, t5 in [("final", arts["T4"], arts["T5"]), ("pre_T5_revision", arts["T4"], pre5),
                                      ("pre_T4_and_T5_revision", pre4, pre5)]:
                    code = code_of(t5, pkg); a = dict(arts); a["T4"] = t4; a["T5"] = t5
                    comp, _ = evaluate_completeness(case, code, None); cons, det = evaluate_consistency(case, a, code)
                    ctrl_rows.append(dict(config=SHORT[cfg], case=ck, variant=label, completeness=round(comp, 4), consistency=round(cons, 4),
                                          main_classes=len([f for f in extract_java(t5, pkg) if not f.is_test]), t5_chars=len(t5),
                                          design_classes=det["design_classes_total"]))

    # ---- A. descriptive stats
    A = {}
    for cfg in CONFIGS:
        rr = [r for r in rows if r["config"] == SHORT[cfg]]
        A[SHORT[cfg]] = {m: stats([r[m] * 100 for r in rr]) for m in ["completeness", "consistency"]}
    # ---- paired differences
    P = {}
    for a, b in PAIRS:
        key = f"{SHORT[b]}-{SHORT[a]}"; P[key] = {}
        for m in ["completeness", "consistency", "concept_trace", "operation_trace", "design_trace"]:
            d = [100 * (next(r[m] for r in rows if r["config"] == SHORT[b] and r["case"] == c) -
                        next(r[m] for r in rows if r["config"] == SHORT[a] and r["case"] == c)) for c in CASES]
            P[key][m] = dict(per_case=dict(zip(CASES, [round(x, 2) for x in d])), **stats(d), signflip_p=signflip_p(d))
    # ---- duplicate checks
    dup = {}
    vals = {}
    for r in rows:
        for m in ["completeness", "consistency"]:
            vals.setdefault((m, r[m]), []).append(f"{r['config']}/{r['case']}")
    dup["repeated_metric_values"] = {f"{m}={v}": cells for (m, v), cells in vals.items() if len(cells) > 1}
    ident = {}
    for t in SIX_STEP_ORDER:
        for a, b in PAIRS:
            for c in CASES:
                ra = next(x for x in tasks_rows if x["config"] == SHORT[a] and x["case"] == c and x["task"] == t)
                rb = next(x for x in tasks_rows if x["config"] == SHORT[b] and x["case"] == c and x["task"] == t)
                ident[f"{SHORT[a]}vs{SHORT[b]}/{c}/{t}"] = dict(final_identical=ra["sha"] == rb["sha"],
                                                               nocontroller_final_eq_controller_pre=ra["sha"] == rb.get("pre_sha"))
    dup["paired_artifact_identity"] = ident
    # Hermes cross-check: identical artifacts per cell, and first divergence for C1
    herm = {}
    for cfg in CONFIGS:
        for c in CASES:
            rc, rh = run_dir(RES, cfg, c), run_dir(HERMES, cfg, c)
            if not rh:
                continue
            same = sum((rc / "artifacts" / SIX_STEP_TASKS[t].artifact_filename).read_bytes() ==
                       (rh / "artifacts" / SIX_STEP_TASKS[t].artifact_filename).read_bytes() for t in SIX_STEP_ORDER)
            evh = json.loads((rh / "evaluation.json").read_text())
            first = None
            if same < 6:
                cc, ch = calls(rc), calls(rh)
                for i, (x, y) in enumerate(zip(cc, ch)):
                    req_same = x["request"].get("messages") == y["request"].get("messages") and x["request"].get("options") == y["request"].get("options")
                    resp_same = x.get("response_content") == y.get("response_content")
                    if not (req_same and resp_same):
                        first = dict(index=i, task=x["task_id"], actor=x["actor"], request_identical=req_same, response_identical=resp_same,
                                     crewai_chars=len(x.get("response_content") or ""), hermes_chars=len(y.get("response_content") or ""))
                        break
            herm[f"{SHORT[cfg]}/{c}"] = dict(identical_artifacts=same, hermes_completeness=evh["completeness"], hermes_consistency=evh["consistency"],
                                             first_divergence=first)
    dup["hermes_vs_crewai"] = herm

    (OUT / "summary.json").write_text(json.dumps(dict(A=A, paired=P, duplicates=dup), indent=2, default=str))
    (OUT / "task_level.json").write_text(json.dumps(tasks_rows, indent=2, default=str))
    (OUT / "counterfactual_t5.json").write_text(json.dumps(ctrl_rows, indent=2))
    with open(OUT / "runs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("ok", len(rows), "runs", len(tasks_rows), "task rows")


if __name__ == "__main__":
    main()
