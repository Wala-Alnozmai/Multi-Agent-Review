"""Probe candidate models on the real T8 implementation task.

Why this exists: T8 is the sole remaining blocker for the study's headline metric.
Eight of ten runs cannot be scored behaviourally because the implementation does
not compile, so the acceptance suite never executes. Swapping a model is cheap;
swapping the WRONG model wastes hours of generation. This script runs one real
T8 task per candidate, compiles the result, and runs the fixed acceptance suite,
so the choice is made on evidence rather than reputation.

Usage:
    python probe_t8.py qwen2.5-coder:7b-instruct codellama:7b-instruct
"""

from __future__ import annotations

import json
import pathlib
import sys
import tempfile
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from maspipe.config import load_case_study, load_config          # noqa: E402
from maspipe.javabuild import build_and_test                     # noqa: E402
from maspipe.pipeline import Pipeline                            # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent
ACCEPTANCE = ROOT / "acceptance"
OUT = ROOT / "probe_t8_results.json"


def probe(model: str, case_key: str) -> dict:
    """Run T8 alone with `model`, then compile and score the result."""
    case = load_case_study(case_key)
    cfg = load_config("c2_heterogeneous")

    # Swap ONLY T8; every other setting stays as configured so the probe measures
    # the checkpoint rather than a changed protocol.
    import dataclasses
    t8 = dataclasses.replace(cfg.models["T8"], model=model)
    models = dict(cfg.models)
    models["T8"] = t8
    cfg = dataclasses.replace(cfg, models=models)

    # Feed the SAME upstream design artifacts every candidate sees, taken from a
    # completed run, so differences cannot come from different inputs.
    src = sorted((ROOT / "results" / "c2_heterogeneous" / case_key).glob("seed1-*"))[-1]
    upstream = {}
    for dep in ("T6", "T7"):
        name = {"T6": "T6_sequence_diagrams.md", "T7": "T7_design_class_diagram.md"}[dep]
        upstream[dep] = (src / "artifacts" / name).read_text()

    t0 = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        p = Pipeline(cfg, case, 1, pathlib.Path(tmp) / "probe")
        p.artifacts.update(upstream)
        result = p.run_task("T8")
        impl = result.artifact

        pkg = case.ground_truth.get("java_package", "app")
        build = build_and_test(
            impl, "", pkg, pathlib.Path(tmp) / "java",
            acceptance_dir=ACCEPTANCE / case_key,
        )

    passed = build.acceptance_total - build.acceptance_failed - build.acceptance_errors
    return {
        "model": model,
        "case": case_key,
        "seconds": round(time.time() - t0, 1),
        "approved": result.approved,
        "iterations": result.iterations_used,
        "chars": len(impl),
        "classes": len(build.main_files),
        "class_names": build.main_files,
        "compiles": build.compile_ok,
        "compile_errors": build.compile_errors,
        "has_imports": "import " in impl,
        "acceptance_ran": build.acceptance_ran,
        "acceptance_passed": passed if build.acceptance_ran else 0,
        "acceptance_total": build.acceptance_total,
        "acceptance_failures": build.acceptance_failures[:6],
        "compile_symbols": sorted({
            line.split("symbol:")[1].strip()
            for line in (build.compile_log or "").splitlines()
            if "symbol:" in line
        })[:8],
    }


def main() -> int:
    models = sys.argv[1:] or ["qwen2.5-coder:7b-instruct"]
    case_key = "cs1_ucras"
    rows = []
    for m in models:
        print(f"\n{'='*70}\n=== probing {m} on {case_key}\n{'='*70}", flush=True)
        try:
            row = probe(m, case_key)
        except Exception as exc:
            row = {"model": m, "case": case_key, "error": f"{type(exc).__name__}: {exc}"}
        rows.append(row)
        print(json.dumps(row, indent=2), flush=True)
        OUT.write_text(json.dumps(rows, indent=2))

    print(f"\n{'='*70}\nSUMMARY (baseline: deepseek-coder:6.7b = 6 classes, no compile, 44 errors)")
    print(f"{'model':32s} {'cls':>4s} {'imp':>4s} {'cmp':>5s} {'accept':>8s} {'min':>6s}")
    for r in rows:
        if "error" in r:
            print(f"{r['model']:32s} ERROR: {r['error'][:60]}")
            continue
        acc = f"{r['acceptance_passed']}/{r['acceptance_total']}" if r["acceptance_ran"] else "not run"
        print(f"{r['model']:32s} {r['classes']:4d} {str(r['has_imports']):>4s} "
              f"{str(r['compiles']):>5s} {acc:>8s} {r['seconds']/60:6.1f}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
