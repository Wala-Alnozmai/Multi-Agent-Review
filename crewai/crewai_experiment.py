#!/usr/bin/env python3
"""CrewAI experiment runner: preflight, one cell, validation, resumable 12-cell batch.

    python crewai_experiment.py preflight
    python crewai_experiment.py run      --config c1_homogeneous --case cs1_ucras [--seed 1]
    python crewai_experiment.py validate --run results_crewai/<config>/<case>/<run>
    python crewai_experiment.py batch    [--resume] [--dry-run]

Outputs go only to ``results_crewai/`` (historical ``pipeline/results`` is never
written). A cell counts as complete ONLY when ``validate`` passes on its run
directory; failed/partial runs stay on disk for diagnosis and are rerun fresh.
Validation checks execution integrity (exactly T1–T6, every model call answered
by the configured model on 127.0.0.1:11439 with the configured settings,
artifact hand-off, controller on/off, build + evaluation files). Software
quality is measured, never used as a completion gate.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent
PIPELINE = ROOT / "pipeline"
RESULTS_ROOT = ROOT / "results_crewai"
LOG_ROOT = ROOT / "logs_crewai"
ENDPOINT = "http://127.0.0.1:11439"
CONFIGS = ["c1_homogeneous", "c2_heterogeneous", "c3_heterogeneous_controller", "c4_homogeneous_controller"]
CASES = ["cs1_ucras", "cs2_shems", "cs4_ckms"]
TASK_ORDER = ["T1", "T2", "T3", "T4", "T5", "T6"]

sys.path.insert(0, str(PIPELINE))
os.environ["OLLAMA_HOST"] = "127.0.0.1:11439"


def safe_results_root(value: str | None) -> pathlib.Path:
    path = pathlib.Path(value).resolve() if value else RESULTS_ROOT.resolve()
    if not path.is_relative_to(RESULTS_ROOT.resolve()):
        raise ValueError("CrewAI rerun outputs must stay inside results_crewai/")
    return path


# ----------------------------------------------------------------- preflight

def required_models() -> list[str]:
    """Bare tags used by C1–C4 (num_ctx is sent per request, no derived tags)."""
    from maspipe.config import load_config
    out: set[str] = set()
    for name in CONFIGS:
        cfg = load_config(name)
        for s in list(cfg.models.values()) + [s for s in (cfg.controller, cfg.judge) if s]:
            if s.provider != "ollama":
                continue
            if s.base_url.rstrip("/") != ENDPOINT:
                raise SystemExit(f"{name}: endpoint {s.base_url} is not {ENDPOINT}")
            out.add(s.model)
    return sorted(out)


def cmd_preflight(args: argparse.Namespace) -> int:
    from maspipe.ollama_models import served_models
    served = served_models(ENDPOINT)
    print(f"ollama endpoint: {ENDPOINT} ({len(served)} models served)")
    missing = [m for m in required_models() if m not in served]
    for m in required_models():
        print(f"  {'ok' if m in served else 'MISSING'} {m}")
    print("preflight PASSED" if not missing else f"preflight FAILED: missing {missing}")
    return 0 if not missing else 1


# ----------------------------------------------------------------- validation

def _sha(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_run(run_dir: pathlib.Path) -> list[str]:
    """Return integrity problems ([] means complete and valid)."""
    from maspipe.config import load_config
    from maspipe.tasks import SIX_STEP_TASKS

    p: list[str] = []
    warnings: list[str] = []
    run_dir = pathlib.Path(run_dir)
    need = ["manifest.json", "trace.json", "model_calls.jsonl", "build.json", "evaluation.json", "run.log"]
    missing = [f for f in need if not (run_dir / f).is_file()]
    if missing:
        return [f"missing files: {missing}"]

    manifest = json.loads((run_dir / "manifest.json").read_text())
    trace = json.loads((run_dir / "trace.json").read_text())
    cfg = load_config(manifest["config_name"])
    env = manifest.get("environment", {})
    if (env.get("ollama_endpoint") or "").rstrip("/") != ENDPOINT:
        p.append(f"manifest endpoint {env.get('ollama_endpoint')} != {ENDPOINT}")
    if trace.get("task_set") != "six_step":
        p.append(f"task_set {trace.get('task_set')} != six_step")
    ids = [t["task_id"] for t in trace.get("tasks", [])]
    if ids != TASK_ORDER:
        p.append(f"tasks ran {ids}, expected {TASK_ORDER}")

    def tag_of(spec) -> str:
        return spec.model  # bare tag; num_ctx travels in request options

    worker = {t: tag_of(cfg.model_for(t)) for t in TASK_ORDER}
    ctrl = tag_of(cfg.controller) if cfg.controller else None

    artifacts: dict[str, str] = {}
    for t in trace.get("tasks", []):
        tid = t["task_id"]
        if tid not in SIX_STEP_TASKS:
            continue
        if t.get("model") != f"ollama/{worker[tid]}":
            p.append(f"{tid} trace model {t.get('model')} != ollama/{worker[tid]}")
        f = run_dir / "artifacts" / SIX_STEP_TASKS[tid].artifact_filename
        if not f.is_file() or not f.read_text().strip():
            p.append(f"{tid} artifact {f.name} missing or empty")
        else:
            artifacts[tid] = f.read_text()

    calls = [json.loads(l) for l in (run_dir / "model_calls.jsonl").read_text().splitlines() if l.strip()]
    if not calls:
        p.append("no model calls recorded")
    per: dict[tuple, int] = {}
    for c in calls:
        tid, actor = c.get("task_id"), c.get("actor")
        per[(tid, actor)] = per.get((tid, actor), 0) + 1
        where = f"call #{c.get('seq')} ({tid}/{actor})"
        if c.get("url") != ENDPOINT + "/api/chat":
            p.append(f"{where}: url {c.get('url')}")
        if c.get("status") != 200 or c.get("error"):
            p.append(f"{where}: status {c.get('status')} error {str(c.get('error'))[:160]}")
        if tid not in TASK_ORDER:
            p.append(f"{where}: unlabelled/unknown task")
            continue
        if actor == "controller":
            if ctrl is None:
                p.append(f"{where}: controller call in a no-controller config")
            elif c.get("model") != ctrl:
                p.append(f"{where}: model {c.get('model')} != controller {ctrl}")
            else:
                s = c.get("settings", {})
                exp = {"temperature": 0.0, "top_p": 1.0, "seed": manifest["seed"],
                       "num_ctx": cfg.controller.num_ctx, "num_predict": cfg.controller.max_tokens}
                for k, v in exp.items():
                    if s.get(k) != v:
                        p.append(f"{where}: controller {k}={s.get(k)} expected {v}")
            continue
        if actor not in ("producer", "reviewer", "producer_controller_revision"):
            p.append(f"{where}: unknown actor")
            continue
        spec = cfg.model_for(tid)
        if c.get("model") != worker[tid]:
            p.append(f"{where}: model {c.get('model')} != {worker[tid]}")
        msgs = c.get("request", {}).get("messages", [])
        if [m.get("role") for m in msgs] != ["system", "user"] or \
                not msgs[0]["content"].count("\nGoal: ") or "\n\nExpected output:\n" not in msgs[1]["content"]:
            p.append(f"{where}: request is not in the Hermes-aligned two-message format")
        if c.get("actual_model") not in (None, worker[tid]):
            p.append(f"{where}: server answered with {c.get('actual_model')}")
        s = c.get("settings", {})
        exp = {"temperature": spec.temperature, "top_p": spec.top_p, "seed": manifest["seed"],
               "num_ctx": spec.num_ctx, "num_predict": spec.max_tokens}
        for k, v in exp.items():
            if s.get(k) != v:
                p.append(f"{where}: {k}={s.get(k)} expected {v}")
    for t in trace.get("tasks", []):
        tid = t["task_id"]
        if per.get((tid, "producer"), 0) < 1:
            p.append(f"{tid}: no producer call recorded")
        if per.get((tid, "reviewer"), 0) < len(t.get("reviews", [])):
            p.append(f"{tid}: {len(t.get('reviews', []))} reviews in trace but "
                     f"{per.get((tid, 'reviewer'), 0)} reviewer calls")
    inv: dict = {}
    for c in calls:
        inv[c.get("invocation")] = inv.get(c.get("invocation"), 0) + 1
    extra = {k: v for k, v in inv.items() if v != 1}
    if extra:
        warnings.append(f"CrewAI made more than one HTTP call in {len(extra)} invocation(s): {extra}")
    if ctrl and not any(a == "controller" for (_, a) in per):
        p.append("controller config but no controller calls recorded")
    if (run_dir / "controller_ledger.json").exists() != bool(cfg.controller):
        p.append("controller_ledger.json presence does not match config")
    if (run_dir / "orchestrator_report.json").exists() != bool(cfg.orchestrator_mode and cfg.controller):
        p.append("orchestrator_report.json presence does not match config")

    # artifact flow: each final upstream artifact appears in the task's producer request
    for tid in TASK_ORDER:
        for dep in SIX_STEP_TASKS[tid].upstream:
            body = artifacts.get(dep, "").strip()
            if not body:
                continue
            reqs = [json.dumps(c.get("request", {}).get("messages", []), ensure_ascii=False)
                    for c in calls if c.get("task_id") == tid and c.get("actor") == "producer"]
            needle = json.dumps(body, ensure_ascii=False)[1:-1]
            if not any(needle in r for r in reqs):
                p.append(f"{tid}: final {dep} artifact not found in its producer input")

    ev = json.loads((run_dir / "evaluation.json").read_text())
    for k in ("completeness", "consistency"):
        if not isinstance(ev.get(k), (int, float)):
            p.append(f"evaluation.json lacks numeric {k}")
    if "total wall time" not in (run_dir / "run.log").read_text():
        p.append("run.log has no completion line")
    validate_run.warnings = warnings  # type: ignore[attr-defined]
    return p


def mark_complete(run_dir: pathlib.Path) -> None:
    files = sorted(f for f in run_dir.rglob("*") if f.is_file() and f.name != "COMPLETE.json"
                   and "target" not in f.parts)
    (run_dir / "COMPLETE.json").write_text(json.dumps({
        "validated_at": dt.datetime.now().astimezone().isoformat(),
        "sha256": {str(f.relative_to(run_dir)): _sha(f) for f in files},
    }, indent=1))


def is_complete(run_dir: pathlib.Path) -> bool:
    marker = run_dir / "COMPLETE.json"
    if not marker.is_file():
        return False
    try:
        hashes = json.loads(marker.read_text())["sha256"]
        if any(_sha(run_dir / f) != h for f, h in hashes.items()):
            return False
    except Exception:
        return False
    return not validate_run(run_dir)


def cmd_validate(args: argparse.Namespace) -> int:
    run_dir = pathlib.Path(args.run).resolve()
    problems = validate_run(run_dir)
    warnings = getattr(validate_run, "warnings", [])
    (run_dir / "validation.json").write_text(json.dumps(
        {"valid": not problems, "problems": problems, "warnings": warnings}, indent=1))
    for w in warnings:
        print(f"  ! {w}")
    for x in problems:
        print(f"  ✗ {x}")
    if problems:
        print(f"INVALID: {run_dir}")
        return 1
    mark_complete(run_dir)
    print(f"complete: six-task execution and evaluation verified — {run_dir}")
    return 0


# ----------------------------------------------------------------- running

def run_cell(config: str, case: str, seed: int, results_root: pathlib.Path) -> int:
    before = set((results_root / config / case).glob(f"seed{seed}-*"))
    cmd = [sys.executable, "-u", "-m", "maspipe.cli", "run", "--config", config, "--case", case,
           "--seed", str(seed), "--results-root", str(results_root), "--no-judge"]
    rc = subprocess.run(cmd, cwd=PIPELINE, env=dict(os.environ, OLLAMA_HOST="127.0.0.1:11439")).returncode
    new = sorted(set((results_root / config / case).glob(f"seed{seed}-*")) - before)
    if not new:
        print(f"FAILED: {config} × {case}: no run directory created (exit {rc})")
        return rc or 1
    run_dir = new[-1]
    if rc != 0:
        print(f"FAILED: {config} × {case}: pipeline exit {rc}; partial run kept at {run_dir}")
        return rc
    return cmd_validate(argparse.Namespace(run=str(run_dir)))


def cmd_run(args: argparse.Namespace) -> int:
    if args.config not in CONFIGS or args.case not in CASES:
        raise SystemExit(f"config must be one of {CONFIGS}; case one of {CASES}")
    return run_cell(args.config, args.case, args.seed, safe_results_root(args.results_root))


def cmd_batch(args: argparse.Namespace) -> int:
    root = safe_results_root(args.results_root)
    cells = [(c, k) for c in CONFIGS for k in CASES]
    if args.dry_run:
        for c, k in cells:
            done = [d for d in sorted((root / c / k).glob(f"seed{args.seed}-*")) if is_complete(d)]
            print(f"{c} {k} seed={args.seed}" + ("  [complete — would skip]" if args.resume and done else ""))
        return 0
    if cmd_preflight(args) != 0:
        return 1
    for i, (c, k) in enumerate(cells, 1):
        done = [d for d in sorted((root / c / k).glob(f"seed{args.seed}-*")) if is_complete(d)]
        if args.resume and done:
            print(f"[{i}/{len(cells)}] SKIP {c} × {k}: validated run {done[-1].name}")
            continue
        print(f"\n[{i}/{len(cells)}] RUN {c} × {k}  ({dt.datetime.now():%Y-%m-%d %H:%M:%S})", flush=True)
        rc = run_cell(c, k, args.seed, root)
        if rc != 0:
            print(f"\nBATCH STOPPED at [{i}/{len(cells)}] {c} × {k} (exit {rc}). Fix and rerun with --resume.")
            return rc
    print(f"\nBATCH COMPLETE: {len(cells)}/{len(cells)} cells validated")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("preflight").set_defaults(func=cmd_preflight)
    r = sub.add_parser("run")
    r.add_argument("--config", required=True)
    r.add_argument("--case", required=True)
    r.add_argument("--seed", type=int, default=1)
    r.add_argument("--results-root", default=None)
    r.set_defaults(func=cmd_run)
    v = sub.add_parser("validate")
    v.add_argument("--run", required=True)
    v.set_defaults(func=cmd_validate)
    b = sub.add_parser("batch")
    b.add_argument("--resume", action="store_true")
    b.add_argument("--dry-run", action="store_true")
    b.add_argument("--seed", type=int, default=1)
    b.add_argument("--results-root", default=None)
    b.set_defaults(func=cmd_batch)
    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
