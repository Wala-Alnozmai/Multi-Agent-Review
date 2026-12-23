"""Pin the served context window for Ollama models.

CrewAI 1.x reaches Ollama through an OpenAI-compatible chat-completions client,
which rejects Ollama-only options such as ``num_ctx``. Passing it per request is
therefore impossible, and the served default silently governs the context
window — which would quietly truncate the upstream artifacts that later tasks
depend on, and would differ between machines.

The fix is to bake the context length into a derived model: ``llama3:8b`` with
``num_ctx: 8192`` becomes ``llama3:8b-ctx8k``, created once from a Modelfile.
The derived tag is what gets recorded in the run manifest, so the context window
is part of the pinned, reproducible model identity rather than an ambient
default.

Server scoping (fairness fix)
-----------------------------
Every lookup, creation and verification is made against the SAME Ollama server
the experiment sends its chat requests to (the config's ``base_url``; fallback
``OLLAMA_HOST``, then 127.0.0.1:11439). Earlier versions shelled out to
``ollama list`` / ``ollama create`` without ``OLLAMA_HOST``; the CLI then talked
to a different server, the derived tag was "created" there, and the real
endpoint answered HTTP 404 — silently removing whole tasks from C2/C3.

A derived tag is accepted only when it is provably the base model plus
``num_ctx``: same weights blob (FROM), same chat template, same system prompt,
and parameters identical except for ``num_ctx``.
"""

from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import urllib.error
import urllib.request

DEFAULT_OLLAMA_HOST = "127.0.0.1:11439"


class ContextPinError(RuntimeError):
    """Raised when a requested context window could not be pinned.

    Falling back to the served default silently would let one configuration run
    at a different context length than another, which is a confound rather than
    a minor degradation — so runs fail loudly instead.
    """


def ollama_base_url(base_url: str | None = None) -> str:
    """Native Ollama root URL (no /v1) for the experiment server."""
    raw = base_url or os.environ.get("OLLAMA_HOST") or DEFAULT_OLLAMA_HOST
    if "://" not in raw:
        raw = f"http://{raw}"
    raw = raw.rstrip("/")
    if raw.endswith("/v1"):
        raw = raw[:-3]
    return raw


def _host_for_cli(base_url: str | None) -> str:
    return ollama_base_url(base_url).split("://", 1)[1]


def _api(base_url: str | None, path: str, payload: dict | None = None, timeout: int = 60) -> dict:
    url = ollama_base_url(base_url) + path
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)


def served_models(base_url: str | None = None) -> dict[str, str]:
    """{tag: digest} from the experiment server's /api/tags."""
    return {m["name"]: m.get("digest", "") for m in _api(base_url, "/api/tags").get("models", [])}


def context_tag(model: str, num_ctx: int) -> str:
    """Name of the derived model that pins ``num_ctx`` (e.g. llama3:8b-ctx8k)."""
    if num_ctx % 1024 == 0:
        suffix = f"ctx{num_ctx // 1024}k"
    else:
        suffix = f"ctx{num_ctx}"
    return f"{model}-{suffix}"


def model_exists(tag: str, base_url: str | None = None) -> bool:
    """True only if the experiment server itself serves ``tag``."""
    try:
        return tag in served_models(base_url)
    except (urllib.error.URLError, OSError, ValueError):
        return False


def _norm_params(text: str) -> list[str]:
    return sorted(" ".join(line.split()) for line in (text or "").splitlines() if line.strip())


def derivation_problems(model: str, tag: str, num_ctx: int, base_url: str | None = None) -> list[str]:
    """Differences between ``tag`` and ``model`` other than the pinned num_ctx."""
    base = _api(base_url, "/api/show", {"model": model})
    derived = _api(base_url, "/api/show", {"model": tag})
    problems: list[str] = []

    def _from(d: dict) -> list[str]:
        return [l for l in d.get("modelfile", "").splitlines() if l.startswith("FROM ")]

    if _from(base) != _from(derived):
        problems.append("weights blob (FROM) differs")
    for key in ("template", "system"):
        if (base.get(key) or "") != (derived.get(key) or ""):
            problems.append(f"{key} differs")
    bp = [p for p in _norm_params(base.get("parameters", "")) if not p.startswith("num_ctx ")]
    dp = _norm_params(derived.get("parameters", ""))
    if f"num_ctx {num_ctx}" not in dp:
        problems.append(f"num_ctx {num_ctx} not set")
    dp = [p for p in dp if not p.startswith("num_ctx ")]
    if bp != dp:
        problems.append(f"parameters differ: base={bp} derived={dp}")
    return problems


def ensure_context_model(
    model: str, num_ctx: int | None, strict: bool = True, base_url: str | None = None
) -> tuple[str, str]:
    """Return (tag to use, note). Creates the derived model if it is missing.

    All checks run against ``base_url`` (the server the chat requests go to).
    With ``strict=True`` (the default, used by every experimental run) a failure
    to pin the context window raises ContextPinError rather than quietly falling
    back to the served default: an unpinned run is not comparable to a pinned
    one, so it must not be produced by accident.
    """
    if not num_ctx:
        return model, "num_ctx not requested; using served default"

    endpoint = ollama_base_url(base_url)
    tag = context_tag(model, num_ctx)

    def _fail(reason: str) -> tuple[str, str]:
        if strict:
            raise ContextPinError(
                f"could not pin num_ctx={num_ctx} for {model} on {endpoint}: {reason}. "
                f"Create it manually with: printf 'FROM {model}\\n"
                f"PARAMETER num_ctx {num_ctx}\\n' > Modelfile && "
                f"OLLAMA_HOST={_host_for_cli(base_url)} ollama create {tag} -f Modelfile"
            )
        return model, f"{reason}; using served default context"

    def _verified(note: str) -> tuple[str, str]:
        try:
            problems = derivation_problems(model, tag, num_ctx, base_url)
        except (urllib.error.URLError, OSError, ValueError) as exc:
            return _fail(f"could not verify derived model ({exc})")
        if problems:
            return _fail(f"{tag} is not exactly {model}+num_ctx: {'; '.join(problems)}")
        return tag, note

    if model_exists(tag, base_url):
        return _verified(f"reusing pinned model {tag} (num_ctx={num_ctx}) on {endpoint}")
    if not model_exists(model, base_url):
        return _fail(f"base model {model} is not served by {endpoint}")

    ollama = shutil.which("ollama")
    if ollama is None:
        return _fail("ollama CLI not found")

    # `ollama create -f -` (Modelfile on stdin) is not supported by all Ollama
    # versions — it fails with "no Modelfile". Always write a real file.
    import tempfile

    env = dict(os.environ, OLLAMA_HOST=_host_for_cli(base_url))
    with tempfile.TemporaryDirectory() as tmp:
        modelfile = pathlib.Path(tmp) / "Modelfile"
        modelfile.write_text(f"FROM {model}\nPARAMETER num_ctx {num_ctx}\n")
        proc = subprocess.run(
            [ollama, "create", tag, "-f", str(modelfile)],
            capture_output=True, text=True, timeout=900, env=env,
        )
    if proc.returncode != 0:
        return _fail(f"ollama create failed ({proc.stderr.strip()[:200]})")
    if not model_exists(tag, base_url):
        return _fail(f"ollama create reported success but {endpoint} does not serve {tag}")
    return _verified(f"created pinned model {tag} (num_ctx={num_ctx}) on {endpoint}")
