"""First-divergence audit: where do two runs stop producing identical model traffic?

Classifies each paired run by the FIRST call that differs:
  * same_request_diff_response -> server-side nondeterminism (noise, not treatment)
  * diff_request               -> inputs changed (e.g. a controller revision upstream)
Pairs: C2 vs C3, C1 vs C4 (controller effect) and CrewAI vs Hermes per cell (pure rerun).
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
R = ROOT / "results_crewai"; H = ROOT.parent / "controlleragent-hermes" / "results_hermes"
CASES = ["cs1_ucras", "cs2_shems", "cs4_ckms"]
CFG = {"C1": "c1_homogeneous", "C2": "c2_heterogeneous", "C3": "c3_heterogeneous_controller", "C4": "c4_homogeneous_controller"}


def rd(root, cfg, c):
    return sorted(p for p in (root / cfg / c).glob("seed1-*") if (p / "evaluation.json").exists())[-1]


def norm(c):
    req = c["request"]
    resp = c.get("response_content")
    if resp is None:
        resp = ((c.get("response") or {}).get("message") or {}).get("content")
    return dict(task=c["task_id"], actor=c["actor"], model=req.get("model"), messages=req.get("messages"),
                options=req.get("options"), response=resp or "")


def load(p):
    return [norm(json.loads(l)) for l in open(p / "model_calls.jsonl") if l.strip()]


def first_div(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        same_req = (x["model"], x["messages"], x["options"]) == (y["model"], y["messages"], y["options"])
        if same_req and x["response"] == y["response"]:
            continue
        k = next((j for j in range(min(len(x["response"]), len(y["response"]))) if x["response"][j] != y["response"][j]), None)
        return dict(index=i, task_a=x["task"], actor_a=x["actor"], task_b=y["task"], actor_b=y["actor"],
                    kind="same_request_diff_response" if same_req else "diff_request",
                    first_diff_char=k, a_snip=x["response"][max(0, (k or 0) - 40):(k or 0) + 90],
                    b_snip=y["response"][max(0, (k or 0) - 40):(k or 0) + 90], a_len=len(x["response"]), b_len=len(y["response"]))
    return dict(index=None, kind="identical_prefix", calls_a=len(a), calls_b=len(b))


out = {}
for na, nb in [("C2", "C3"), ("C1", "C4")]:
    for c in CASES:
        out[f"{na}vs{nb}/{c}"] = first_div(load(rd(R, CFG[na], c)), load(rd(R, CFG[nb], c)))
for n, cfg in CFG.items():
    for c in CASES:
        out[f"crewai_vs_hermes/{n}/{c}"] = first_div(load(rd(R, cfg, c)), load(rd(H, cfg, c)))
(pathlib.Path(__file__).parent / "first_divergence.json").write_text(json.dumps(out, indent=2))
for k, v in out.items():
    print(k, v["kind"], v.get("index"), v.get("task_a"), v.get("actor_a"), "|", v.get("task_b"), v.get("actor_b"),
          "char", v.get("first_diff_char"), v.get("a_len"), v.get("b_len"))
