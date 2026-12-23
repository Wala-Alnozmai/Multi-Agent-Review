"""Wire-level audit of every model call (logging only; never changes requests).

CrewAI model calls (maspipe.native_llm) go through ``httpx``. This
module wraps ``httpx.Client.send`` once per process and appends one JSON line
per ``/api/chat`` (or ``/chat/completions``) request to ``<run_dir>/model_calls.jsonl`` with the
exact request body that left the process (model tag, messages, options:
temperature, top_p, seed, num_ctx, num_predict), the HTTP status, the raw response and timing.

It also refuses any model request whose host is not the experiment's Ollama
endpoint, so a run can never silently fall back to another server/port.

The pipeline/controller label each call with ``audit_context(task_id, actor)``.
CrewAI may run an agent on a worker thread, so the label is a process-global
(runs are strictly sequential), not a contextvar.
"""

from __future__ import annotations

import contextlib
import json
import pathlib
import threading
import time
from typing import Any, Iterator

import httpx

_lock = threading.Lock()
_state: dict[str, Any] = {"path": None, "allowed": None, "task_id": None, "actor": None, "seq": 0}
_installed = False
_original_send = httpx.Client.send


class EndpointViolation(RuntimeError):
    """A model request targeted a server other than the configured endpoint."""


def _netloc(url: str) -> str:
    return httpx.URL(url if "://" in url else f"http://{url}").netloc.decode()


def _audited_send(self: httpx.Client, request: httpx.Request, *args: Any, **kwargs: Any) -> httpx.Response:
    path = request.url.path
    if _state["path"] is None or not (path.endswith("/chat/completions") or path == "/api/chat"):
        return _original_send(self, request, *args, **kwargs)
    netloc = request.url.netloc.decode()
    if _state["allowed"] and netloc != _state["allowed"]:
        raise EndpointViolation(f"model request to {netloc} refused; experiment endpoint is {_state['allowed']}")
    try:
        body = json.loads(request.content.decode() or "{}")
    except Exception:  # pragma: no cover - SDK always sends JSON
        body = {"_unparsed": request.content.decode(errors="replace")}
    record: dict[str, Any] = {
        "task_id": _state["task_id"], "actor": _state["actor"],
        "url": str(request.url), "request": body,
        "model": body.get("model"),
        "stream": body.get("stream"),
        # native /api/chat carries generation settings in "options"
        "settings": dict(body.get("options") or
                         {k: body.get(k) for k in ("temperature", "top_p", "seed", "max_tokens")}),
        "invocation": _state.get("invocation"),
    }
    t0 = time.time()
    try:
        response = _original_send(self, request, *args, **kwargs)
        response.read()
        record["status"] = response.status_code
        try:
            data = response.json()
            record["response"] = data
            record["actual_model"] = data.get("model")
            record["usage"] = data.get("usage") or {
                "prompt_tokens": data.get("prompt_eval_count"),
                "completion_tokens": data.get("eval_count")}
            record["response_content"] = (data.get("message") or {}).get("content")
        except Exception:
            record["response_text"] = response.text
        record["error"] = None if response.status_code < 400 else response.text[:2000]
        return response
    except Exception as exc:
        record["status"] = None
        record["error"] = f"{type(exc).__name__}: {exc}"
        raise
    finally:
        record["seconds"] = round(time.time() - t0, 3)
        with _lock:
            _state["seq"] += 1
            record["seq"] = _state["seq"]
            with pathlib.Path(_state["path"]).open("a") as fh:
                fh.write(json.dumps(record) + "\n")


def install(run_dir: pathlib.Path, allowed_base_url: str) -> pathlib.Path:
    """Start auditing into ``run_dir/model_calls.jsonl``; restrict to one endpoint."""
    global _installed
    path = pathlib.Path(run_dir) / "model_calls.jsonl"
    path.touch()
    _state.update(path=str(path), allowed=_netloc(allowed_base_url), seq=0, task_id=None,
                  actor=None, invocation=None, n_invocations=0)
    if not _installed:
        httpx.Client.send = _audited_send  # type: ignore[method-assign]
        _installed = True
    return path


def uninstall() -> None:
    _state.update(path=None, allowed=None)


@contextlib.contextmanager
def audit_context(task_id: str | None, actor: str) -> Iterator[None]:
    """Label calls; each context is one framework invocation (expected: 1 HTTP call)."""
    prev = (_state["task_id"], _state["actor"], _state.get("invocation"))
    _state["n_invocations"] = _state.get("n_invocations", 0) + 1
    _state["task_id"], _state["actor"], _state["invocation"] = task_id, actor, _state["n_invocations"]
    try:
        yield
    finally:
        _state["task_id"], _state["actor"], _state["invocation"] = prev
