#!/usr/bin/env bash
# Install only this experiment's runtime; never start or modify Ollama.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
command -v uv >/dev/null || { printf '%s\n' 'Install uv first: https://docs.astral.sh/uv/getting-started/installation/' >&2; exit 2; }
test -f .OpenClow-source/run_agent.py || { printf '%s\n' 'Missing vendored .OpenClow-source/; restore the pinned source archive described in OpenClaw_MIGRATION.md.' >&2; exit 2; }
if [[ ! -x .venv-OpenClow/bin/python ]]; then
  uv venv --python 3.14 .venv-OpenClow
fi
uv pip install --python .venv-OpenClow/bin/python -r requirements-OpenClow.lock.txt -e .OpenClow-source
printf '%s\n' 'Experiment runtime installed. No Ollama server or models were created.'
