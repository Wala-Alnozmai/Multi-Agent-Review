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
"""

from __future__ import annotations

import pathlib
import shutil
import subprocess


class ContextPinError(RuntimeError):
    """Raised when a requested context window could not be pinned.

    Falling back to the served default silently would let one configuration run
    at a different context length than another, which is a confound rather than
    a minor degradation — so runs fail loudly instead.
    """


def context_tag(model: str, num_ctx: int) -> str:
    """Name of the derived model that pins ``num_ctx`` (e.g. llama3:8b-ctx8k)."""
    if num_ctx % 1024 == 0:
        suffix = f"ctx{num_ctx // 1024}k"
    else:
        suffix = f"ctx{num_ctx}"
    return f"{model}-{suffix}"


def model_exists(tag: str) -> bool:
    ollama = shutil.which("ollama")
    if ollama is None:
        return False
    proc = subprocess.run([ollama, "list"], capture_output=True, text=True, timeout=60)
    return any(line.split()[0] == tag for line in proc.stdout.splitlines()[1:] if line.strip())


def ensure_context_model(
    model: str, num_ctx: int | None, strict: bool = True
) -> tuple[str, str]:
    """Return (tag to use, note). Creates the derived model if it is missing.

    With ``strict=True`` (the default, used by every experimental run) a failure
    to pin the context window raises ContextPinError rather than quietly falling
    back to the served default: an unpinned run is not comparable to a pinned
    one, so it must not be produced by accident.
    """
    if not num_ctx:
        return model, "num_ctx not requested; using served default"

    tag = context_tag(model, num_ctx)
    if model_exists(tag):
        return tag, f"reusing pinned model {tag} (num_ctx={num_ctx})"

    def _fail(reason: str) -> tuple[str, str]:
        if strict:
            raise ContextPinError(
                f"could not pin num_ctx={num_ctx} for {model}: {reason}. "
                f"Create it manually with: printf 'FROM {model}\\n"
                f"PARAMETER num_ctx {num_ctx}\\n' > Modelfile && "
                f"ollama create {tag} -f Modelfile"
            )
        return model, f"{reason}; using served default context"

    ollama = shutil.which("ollama")
    if ollama is None:
        return _fail("ollama CLI not found")

    # `ollama create -f -` (Modelfile on stdin) is not supported by all Ollama
    # versions — it fails with "no Modelfile". Always write a real file.
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        modelfile = pathlib.Path(tmp) / "Modelfile"
        modelfile.write_text(f"FROM {model}\nPARAMETER num_ctx {num_ctx}\n")
        proc = subprocess.run(
            [ollama, "create", tag, "-f", str(modelfile)],
            capture_output=True, text=True, timeout=900,
        )
    if proc.returncode != 0:
        return _fail(f"ollama create failed ({proc.stderr.strip()[:200]})")
    return tag, f"created pinned model {tag} (num_ctx={num_ctx})"
