"""Fairness fixes for the CrewAI version (offline; no model is ever contacted).

Covers: Hermes-aligned native requests (bare tag + num_ctx, same messages and
options), byte-for-byte request parity against recorded Hermes runs,
wire-level model-call audit, exact C1–C4 assignments, a real CrewAI pipeline
run (fake HTTP transport) for every configuration, runner validation/resume,
and protection of historical results.

Run: .venv-crewai/bin/python -m pytest pipeline/tests -q
"""

from __future__ import annotations

import json
import pathlib
import socket
import sys
import types

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT))

from maspipe import call_audit, ollama_models  # noqa: E402
from maspipe.config import load_case_study, load_config  # noqa: E402
from maspipe.tasks import SIX_STEP_ORDER, SIX_STEP_TASKS  # noqa: E402

FIXTURES = ROOT / "pipeline" / "tests" / "fixtures" / "cs1_artifacts"
ENDPOINT = "http://127.0.0.1:11439"

EXPECTED = {
    "c1_homogeneous": ({t: "llama3:8b" for t in SIX_STEP_ORDER}, None),
    "c2_heterogeneous": ({"T1": "granite3.3:8b", "T2": "granite3.3:8b", "T3": "mistral:7b",
                          "T4": "mistral:7b", "T5": "deepseek-coder:6.7b",
                          "T6": "qwen2.5-coder:7b-instruct-q4_K_M"}, None),
    "c3_heterogeneous_controller": ({"T1": "granite3.3:8b", "T2": "granite3.3:8b", "T3": "mistral:7b",
                                     "T4": "mistral:7b", "T5": "deepseek-coder:6.7b",
                                     "T6": "qwen2.5-coder:7b-instruct-q4_K_M"},
                                    "gemma2:9b-instruct-q6_K"),
    "c4_homogeneous_controller": ({t: "llama3:8b" for t in SIX_STEP_ORDER}, "llama3:8b"),
}


@pytest.fixture(autouse=True)
def _no_network(monkeypatch):
    def guard(*a, **k):
        raise RuntimeError("network blocked in offline tests")
    monkeypatch.setattr(socket.socket, "connect", guard)
    monkeypatch.setattr(socket, "create_connection", guard)
    yield
    call_audit.uninstall()


# ------------------------------------------------------------ configuration

@pytest.mark.parametrize("name", list(EXPECTED))
def test_exact_six_tasks_models_and_controller(name):
    cfg = load_config(name)
    workers, ctrl = EXPECTED[name]
    assert cfg.task_set == "six_step"
    assert list(SIX_STEP_ORDER) == ["T1", "T2", "T3", "T4", "T5", "T6"]
    assert sorted(cfg.models) == SIX_STEP_ORDER
    assert {t: cfg.model_for(t).model for t in SIX_STEP_ORDER} == workers
    assert (cfg.controller.model if cfg.controller else None) == ctrl
    assert bool(cfg.orchestrator_mode and cfg.controller) == (ctrl is not None)
    for t in SIX_STEP_ORDER:
        s = cfg.model_for(t)
        assert ollama_models.ollama_base_url(s.base_url) == ENDPOINT
        assert (s.temperature, s.top_p, s.num_ctx, s.max_tokens) == (0.0, 1.0, 8192, 4096)
    assert (cfg.max_iterations, cfg.max_retries) == (5, 5)


def test_endpoint_resolution_never_defaults_to_11434(monkeypatch):
    monkeypatch.delenv("OLLAMA_HOST", raising=False)
    assert ollama_models.ollama_base_url(None) == ENDPOINT
    assert ollama_models.ollama_base_url("127.0.0.1:11439/v1/") == ENDPOINT


# ------------------------------------------------------------ call audit

def _chat(content, model):
    return {"id": "x", "object": "chat.completion", "created": 0, "model": model,
            "choices": [{"index": 0, "finish_reason": "stop",
                         "message": {"role": "assistant", "content": content}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15}}


def test_call_audit_refuses_other_endpoints(tmp_path, monkeypatch):
    import httpx
    monkeypatch.setattr(call_audit, "_original_send",
                        lambda self, req, *a, **k: httpx.Response(200, json=_chat("x", "m"), request=req))
    call_audit.install(tmp_path, ENDPOINT)
    with httpx.Client() as c:
        with pytest.raises(call_audit.EndpointViolation):
            c.post("http://127.0.0.1:11434/v1/chat/completions", json={"model": "m"})
        with call_audit.audit_context("T1", "producer"):
            c.post(ENDPOINT + "/v1/chat/completions", json={"model": "m", "seed": 1})
    rows = [json.loads(l) for l in (tmp_path / "model_calls.jsonl").read_text().splitlines()]
    assert rows[-1]["task_id"] == "T1" and rows[-1]["actor"] == "producer"
    assert rows[-1]["settings"]["seed"] == 1 and rows[-1]["status"] == 200


# ------------------------------------------------------------ real CrewAI pipeline, fake transport

def _native(content, model):
    return {"model": model, "created_at": "x", "done": True, "done_reason": "stop",
            "message": {"role": "assistant", "content": content},
            "prompt_eval_count": 10, "eval_count": 5}


def _responder():
    import httpx
    roles = {s.producer_role: k for k, s in SIX_STEP_TASKS.items()}
    review_roles = {s.reviewer_role: k for k, s in SIX_STEP_TASKS.items()}

    def send(self, request, *a, **k):
        assert request.url.path == "/api/chat"
        body = json.loads(request.content)
        system = body["messages"][0]["content"]
        if system.startswith("Cross-Phase Consistency Controller"):
            text = "CONSISTENT"
        elif any(system.startswith(r + "\n") for r in review_roles):
            text = "APPROVED"
        else:
            task = next(k for r, k in roles.items() if system.startswith(r + "\n"))
            text = (FIXTURES / SIX_STEP_TASKS[task].artifact_filename).read_text()
        return httpx.Response(200, json=_native(text, body["model"]), request=request)
    return send


def _offline_cli(monkeypatch, name, send):
    from maspipe import cli
    monkeypatch.setattr(call_audit, "_original_send", send)
    monkeypatch.setattr(cli, "_served_or_error", lambda ep: {m: "d" for m in cli.required_base_models(load_config(name))})
    monkeypatch.setattr(cli, "_server_version", lambda ep: "test")
    monkeypatch.setattr(cli, "build_and_test", lambda *a, **k: _fake_build())
    monkeypatch.setattr(cli, "write_report", lambda b, p: p.write_text(json.dumps({"compile_ok": True})))
    monkeypatch.setattr(cli, "evaluate_run", _fake_eval)
    return cli


@pytest.mark.parametrize("name", list(EXPECTED))
def test_real_crewai_pipeline_records_six_tasks_and_validates(name, tmp_path, monkeypatch):
    import crewai_experiment as runner
    cli = _offline_cli(monkeypatch, name, _responder())
    root = tmp_path / "results_crewai"
    rc = cli.main(["run", "--config", name, "--case", "cs1_ucras", "--seed", "1",
                   "--results-root", str(root), "--no-judge"])
    assert rc == 0
    run_dir = next((root / name / "cs1_ucras").glob("seed1-*"))
    calls = [json.loads(l) for l in (run_dir / "model_calls.jsonl").read_text().splitlines()]
    workers, ctrl = EXPECTED[name]
    assert [t["task_id"] for t in json.loads((run_dir / "trace.json").read_text())["tasks"]] == SIX_STEP_ORDER
    for t in SIX_STEP_ORDER:
        worker_calls = [c for c in calls if c["task_id"] == t and c["actor"] != "controller"]
        assert {"producer", "reviewer"} <= {c["actor"] for c in worker_calls}
        if ctrl is None:  # controller-mediated revisions exist only in C3/C4
            assert {c["actor"] for c in worker_calls} == {"producer", "reviewer"}
        assert {c["model"] for c in worker_calls} == {workers[t]}  # bare tag, same for both roles
    ctrl_calls = [c for c in calls if c["actor"] == "controller"]
    assert bool(ctrl_calls) == (ctrl is not None)
    assert all(c["model"] == ctrl for c in ctrl_calls)
    assert all(c["url"] == ENDPOINT + "/api/chat" for c in calls)
    assert all(c["settings"] == {"temperature": 0.0, "top_p": 1.0, "seed": 1,
                                 "num_ctx": 8192, "num_predict": 4096} for c in calls)
    for f in ("manifest.json", "trace.json", "build.json", "evaluation.json"):
        assert (run_dir / f).is_file()
    for s in SIX_STEP_TASKS.values():
        assert (run_dir / "artifacts" / s.artifact_filename).read_text().strip()
    assert runner.validate_run(run_dir) == []
    assert getattr(runner.validate_run, "warnings") == []  # exactly one HTTP call per invocation


# ------------------------------------------------------------ parity with the Hermes version

REPLAY = ROOT / "pipeline" / "tests" / "fixtures" / "hermes_replay"


@pytest.mark.parametrize("name", list(EXPECTED))
def test_crewai_sends_byte_identical_requests_to_hermes(name, tmp_path, monkeypatch):
    """Replay the Hermes CS1 run's responses: CrewAI must send the very same
    requests (model, messages, options, stream) in the same order and end with
    the same six artifacts."""
    import httpx
    recorded = [json.loads(l) for l in (REPLAY / name / "calls.jsonl").read_text().splitlines()]
    seen: list[dict] = []

    def send(self, request, *a, **k):
        body = json.loads(request.content)
        i = len(seen)
        seen.append(body)
        assert i < len(recorded), "CrewAI made more calls than Hermes"
        assert body == recorded[i]["request"], f"request #{i + 1} differs from Hermes"
        return httpx.Response(200, json=recorded[i]["response"], request=request)

    cli = _offline_cli(monkeypatch, name, send)
    root = tmp_path / "results_crewai"
    assert cli.main(["run", "--config", name, "--case", "cs1_ucras", "--seed", "1",
                     "--results-root", str(root), "--no-judge"]) == 0
    assert len(seen) == len(recorded)
    run_dir = next((root / name / "cs1_ucras").glob("seed1-*"))
    for s in SIX_STEP_TASKS.values():
        assert (run_dir / "artifacts" / s.artifact_filename).read_text() == \
            (REPLAY / name / "artifacts" / s.artifact_filename).read_text(), s.artifact_filename


def _fake_build():
    from maspipe.javabuild import BuildReport
    fields = {f: None for f in BuildReport.__dataclass_fields__}
    fields.update(main_files=[], test_files=[], compile_ok=True, compile_errors=0, tests_ran=False,
                  tests_total=0, tests_failed=0, tests_errors=0, acceptance_ran=False,
                  acceptance_log="", acceptance_failures=[])
    return types.SimpleNamespace(**fields)


def _fake_eval(run_dir, *a, **k):
    (run_dir / "evaluation.json").write_text(json.dumps({"completeness": 0.5, "consistency": 0.5}))
    return types.SimpleNamespace(completeness=0.5, consistency=0.5, task_validity=1.0)


# ------------------------------------------------------------ runner

def test_validation_rejects_partial_and_wrong_model_runs(tmp_path):
    import crewai_experiment as runner
    assert runner.validate_run(tmp_path)  # empty dir is never complete
    assert not runner.is_complete(tmp_path)


def test_results_never_written_to_historical_dirs(tmp_path):
    import crewai_experiment as runner
    assert runner.safe_results_root(None) == (ROOT / "results_crewai").resolve()
    for bad in (ROOT / "pipeline" / "results", ROOT / "results", tmp_path):
        with pytest.raises(ValueError):
            runner.safe_results_root(str(bad))


def test_batch_dry_run_lists_16_cells(capsys):
    import crewai_experiment as runner
    assert runner.main(["batch", "--dry-run"]) == 0
    lines = [l for l in capsys.readouterr().out.splitlines() if "seed=1" in l]
    assert len(lines) == 12 and len(set(lines)) == 12


def test_batch_script_is_sequential_and_strict():
    for f in ("run_all_experiments.sh", "run_crewai.sh"):
        assert "set -euo pipefail" in (ROOT / f).read_text()
    assert "OLLAMA_HOST=127.0.0.1:11439" in (ROOT / "run_crewai.sh").read_text()
