"""Command-line entry point.

    python -m maspipe.cli run    --config c1_homogeneous --case cs1_ucras --seed 1
    python -m maspipe.cli eval   --run results/<run-dir>
    python -m maspipe.cli report --results results

``run`` executes the nine-task pipeline, builds and tests the generated Java,
then scores the final output — one command produces a complete, auditable run
directory.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import platform
import subprocess
import sys
import time

from .config import (
    REPO_ROOT,
    available_case_studies,
    available_configs,
    load_case_study,
    load_config,
)
from .evaluate import evaluate_run
from .javabuild import BuildReport, build_and_test, prime_maven, write_report
from .pipeline import Pipeline
from . import call_audit
from .ollama_models import ollama_base_url, served_models
from .report import build_report

RESULTS_ROOT = REPO_ROOT / "pipeline" / "results"
ACCEPTANCE_ROOT = REPO_ROOT / "pipeline" / "acceptance"


def results_root_for(value: str | None) -> pathlib.Path:
    """Resolve an optional experiment-specific output root."""
    return pathlib.Path(value) if value else RESULTS_ROOT


def acceptance_dir_for(case_key: str) -> pathlib.Path | None:
    """Directory of hand-written acceptance tests for a case study, if present.

    Absent directory means the behavioural term is simply not measured (and the
    evaluator records that, rather than scoring it as a violation).
    """
    d = ACCEPTANCE_ROOT / case_key
    return d if d.is_dir() and any(d.glob("*.java")) else None


def experiment_endpoint(config) -> str:
    """The single Ollama endpoint every model of this config must use."""
    specs = list(config.models.values())
    specs += [s for s in (config.controller, config.judge) if s is not None]
    urls = {ollama_base_url(s.base_url) for s in specs if s.provider == "ollama"}
    if len(urls) != 1:
        raise SystemExit(f"config {config.name} mixes Ollama endpoints: {sorted(urls)}")
    return urls.pop()


def required_base_models(config) -> list[str]:
    specs = list(config.models.values())
    specs += [s for s in (config.controller, config.judge) if s is not None]
    return sorted({s.model for s in specs if s.provider == "ollama"})


def _environment(endpoint: str | None = None) -> dict:
    def sh(cmd: list[str]) -> str:
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip()
        except Exception:
            return "unavailable"

    return {
        "timestamp": dt.datetime.now().astimezone().isoformat(),
        "python": sys.version,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "java": sh(["java", "-version"]) or sh(["java", "--version"]),
        "maven": sh(["mvn", "-v"]).splitlines()[0] if sh(["mvn", "-v"]) else "unavailable",
        "ollama_endpoint": endpoint,
        "ollama_models": _served_or_error(endpoint),
        "ollama_server_version": _server_version(endpoint),
        "crewai_version": _crewai_version(),
    }


def _served_or_error(endpoint: str | None):
    try:
        return served_models(endpoint)
    except Exception as exc:  # recorded, and the preflight below fails the run
        return f"unavailable: {type(exc).__name__}: {exc}"


def _server_version(endpoint: str | None) -> str:
    try:
        import urllib.request
        with urllib.request.urlopen(ollama_base_url(endpoint) + "/api/version", timeout=10) as r:
            return json.load(r).get("version", "unknown")
    except Exception:
        return "unavailable"


def _crewai_version() -> str:
    try:
        import crewai
        return crewai.__version__
    except Exception:
        return "unavailable"


def cmd_prime(args: argparse.Namespace) -> int:
    ok, log = prime_maven()
    print("maven plugin cache primed" if ok else f"priming FAILED:\n{log[-2000:]}")
    return 0 if ok else 1


def cmd_run(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    case = load_case_study(args.case)
    seed = args.seed

    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    run_dir = results_root_for(getattr(args, "results_root", None)) / \
        config.name / case.key / f"seed{seed}-{stamp}"
    run_dir.mkdir(parents=True, exist_ok=True)

    log_path = run_dir / "run.log"
    log_file = log_path.open("w")

    def log(msg: str) -> None:
        print(msg, flush=True)
        log_file.write(msg + "\n")
        log_file.flush()

    log(f"config      : {config.name} ({config.label})")
    log(f"fingerprint : {config.fingerprint()}")
    log(f"case study  : {case.key} — {case.name}")
    log(f"seed        : {seed}")
    log(f"homogeneous : {config.is_homogeneous}")
    log(f"output      : {run_dir}")

    endpoint = experiment_endpoint(config)
    log(f"ollama      : {endpoint}")
    served = _served_or_error(endpoint)
    missing = [m for m in required_base_models(config)
               if not isinstance(served, dict) or m not in served]
    if missing:
        log(f"PREFLIGHT FAILED: {endpoint} does not serve {missing}")
        log_file.close()
        return 3

    (run_dir / "manifest.json").write_text(json.dumps({
        "config": config.raw,
        "config_name": config.name,
        "config_fingerprint": config.fingerprint(),
        "case_study": case.key,
        "seed": seed,
        "environment": _environment(endpoint),
    }, indent=2))
    call_audit.install(run_dir, endpoint)
    log(f"model calls : {run_dir / 'model_calls.jsonl'}")

    t0 = time.time()
    controller = None
    if config.controller is not None:
        from .controller import Controller
        from .tasks import TASKS, SIX_STEP_TASKS
        tasks_map = SIX_STEP_TASKS if config.task_set == "six_step" else TASKS
        controller = Controller(
            config.controller, case, seed, config.controller_policy, log=log,
            tasks_map=tasks_map,
        )
        log(f"controller   : {config.controller.model} "
            f"(max {controller.max_rounds} consistency rounds/task)")
    pipeline = Pipeline(config, case, seed, run_dir, log=log, controller=controller)
    if getattr(args, "resume_from", None):
        prior = pathlib.Path(args.resume_from)
        if not prior.exists():
            log(f"resume source not found: {prior}")
            return 2
        adopted = pipeline.adopt_completed(prior)
        if not adopted:
            log(f"nothing resumable in {prior}; generating from T1")
        elif controller is not None:
            n = controller.adopt_ledger(prior / "controller_ledger.json", adopted)
            if n:
                log(f"carried forward {n} controller intervention record(s)")
            else:
                log("WARNING: prior controller ledger missing (the run was killed "
                    "before it was written) — controller interventions for the "
                    "resumed tasks are recorded in its run.log but not in the "
                    "ledger JSON; ledger counts below cover newly run tasks only.")
        log("NOTE: resumed tasks were produced by an identical configuration; "
            "their recorded latency belongs to the original run.")
    try:
        pipeline.run()
    except KeyboardInterrupt:
        log("interrupted — partial artifacts and trace retained")
        return 130
    finally:
        if controller is not None:
            controller.write_ledger(run_dir / "controller_ledger.json")
    gen_seconds = time.time() - t0
    log(f"\ngeneration finished in {gen_seconds/60:.1f} min")

    package = case.ground_truth.get("java_package", "app")
    impl_key = "T5" if config.task_set == "six_step" else "T8"
    test_key = "T6" if config.task_set == "six_step" else "T9"
    log("\n=== building and testing generated Java ===")
    build: BuildReport = build_and_test(
        pipeline.artifacts.get(impl_key, ""),
        pipeline.artifacts.get(test_key, ""),
        package,
        run_dir / "java",
        acceptance_dir=acceptance_dir_for(case.key),
    )
    write_report(build, run_dir / "build.json")
    log(f"  main files : {build.main_files}")
    log(f"  test files : {build.test_files}")
    log(f"  compiles   : {build.compile_ok} ({build.compile_errors} error lines)")
    log(f"  tests      : {build.tests_total} run, {build.tests_failed} failed, "
        f"{build.tests_errors} errored  (model-written, not scored)")
    if build.acceptance_ran:
        acc_passed = build.acceptance_total - build.acceptance_failed - build.acceptance_errors
        log(f"  acceptance : {acc_passed}/{build.acceptance_total} passed "
            f"(fixed ground-truth suite)")
        for line in build.acceptance_failures:
            log(f"    ✗ {line}")
    else:
        log(f"  acceptance : did not run — {build.acceptance_log.splitlines()[0][:120]}"
            if build.acceptance_log else "  acceptance : did not run")

    if args.no_eval:
        log("\nevaluation skipped (--no-eval)")
        return 0

    log("\n=== evaluating final output ===")
    ev = evaluate_run(
        run_dir,
        config,
        case,
        seed,
        build,
        use_judge=not args.no_judge,
    )
    log(f"  completeness : {ev.completeness:.3f}")
    log(f"  consistency  : {ev.consistency:.3f}")
    log(f"  baseline V   : {ev.task_validity}")
    log(f"\ntotal wall time {(time.time()-t0)/60:.1f} min")
    log_file.close()
    return 0


def cmd_eval(args: argparse.Namespace) -> int:
    """Re-score an existing run directory without regenerating artifacts."""
    run_dir = pathlib.Path(args.run)
    manifest = json.loads((run_dir / "manifest.json").read_text())
    config = load_config(manifest["config_name"])
    case = load_case_study(manifest["case_study"])
    seed = manifest["seed"]

    build_path = run_dir / "build.json"
    if build_path.exists() and not args.rebuild:
        build = BuildReport(**json.loads(build_path.read_text()))
    else:
        impl_key = "T5" if config.task_set == "six_step" else "T8"
        test_key = "T6" if config.task_set == "six_step" else "T9"
        impl = (run_dir / "artifacts" / (f"T5_implementation.md" if config.task_set == "six_step" else "T8_implementation.md"))
        tests = (run_dir / "artifacts" / (f"T6_tests.md" if config.task_set == "six_step" else "T9_test_suite.md"))
        build = build_and_test(
            impl.read_text() if impl.exists() else "",
            tests.read_text() if tests.exists() else "",
            case.ground_truth.get("java_package", "app"),
            run_dir / "java",
            acceptance_dir=acceptance_dir_for(case.key),
        )
        write_report(build, build_path)

    ev = evaluate_run(
        run_dir,
        config,
        case,
        seed,
        build,
        use_judge=not args.no_judge,
    )
    res: dict[str, Any] = {
        "completeness": ev.completeness,
        "consistency": ev.consistency,
    }
    res.update({
        "compile_ok": build.compile_ok,
        "tests": f"{build.tests_total - build.tests_failed - build.tests_errors}"
                 f"/{build.tests_total}",
    })
    print(json.dumps(res, indent=2))
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    root = pathlib.Path(args.results)
    report = build_report(root)
    print(f"collected {report['n_runs']} run(s)")
    print(f"wrote {root/'runs.csv'}, {root/'report.json'}, {root/'report.md'}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="maspipe", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="generate, build, and evaluate one run")
    p_run.add_argument("--config", default="c1_homogeneous",
                       help=f"one of {available_configs()}")
    p_run.add_argument("--case", default="cs1_ucras",
                       help=f"one of {available_case_studies()}")
    p_run.add_argument("--seed", type=int, default=1)
    p_run.add_argument(
        "--results-root", default=None,
        help="experiment-specific output root (default: primary pipeline/results)",
    )
    p_run.add_argument("--no-eval", action="store_true", help="stop after build/test")
    p_run.add_argument("--no-judge", action="store_true",
                       help="deterministic scoring only, no LLM judge")
    p_run.add_argument("--resume-from", default=None,
                       help="adopt the completed task prefix from an interrupted run "
                            "directory instead of regenerating it (config fingerprint, "
                            "case study, and seed must match exactly)")
    p_run.set_defaults(func=cmd_run)

    p_eval = sub.add_parser("eval", help="re-score an existing run directory")
    p_eval.add_argument("--run", required=True)
    p_eval.add_argument("--rebuild", action="store_true")
    p_eval.add_argument("--no-judge", action="store_true")
    p_eval.set_defaults(func=cmd_eval)

    p_rep = sub.add_parser("report", help="aggregate all runs into CSV + report")
    p_rep.add_argument("--results", default=str(RESULTS_ROOT))
    p_rep.set_defaults(func=cmd_report)

    p_prime = sub.add_parser(
        "prime", help="cache Maven plugins + JUnit once so builds can run offline"
    )
    p_prime.set_defaults(func=cmd_prime)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
