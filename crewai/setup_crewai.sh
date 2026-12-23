#!/usr/bin/env bash
# Create the experiment-owned CrewAI environment (Python 3.12, pinned lock file).
# Does not start Ollama or create models; `./run_crewai.sh preflight` pins -ctx8k tags on 11439.
set -euo pipefail
cd "$(dirname "$0")"
command -v uv >/dev/null || { echo "uv is required" >&2; exit 2; }
[[ -x .venv-crewai/bin/python ]] || uv venv --python 3.12 .venv-crewai
uv pip install --python .venv-crewai/bin/python -r requirements-crewai.lock.txt
echo "CrewAI runtime installed."
