#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
export OpenClaw_HOME="$ROOT/.OpenClow-experiment-home"
export OpenClaw_SOURCE="$ROOT/.OpenClow-source"
export OpenClaw_DISABLE_LAZY_INSTALLS=1
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$ROOT/pipeline:$ROOT/.OpenClow-source"
export OLLAMA_HOST=127.0.0.1:11439
export TMPDIR="${TMPDIR:-$ROOT/.scratch}"
mkdir -p "$TMPDIR" "$OpenClaw_HOME" "$ROOT/results_OpenClaw/_launch_logs"
if [[ ! -x "$ROOT/.venv-OpenClow/bin/python" ]]; then
  printf '%s\n' 'Missing .venv-OpenClow; bootstrap the isolated environment first.' >&2
  exit 2
fi
LOG="$ROOT/results_OpenClaw/_launch_logs/$(date +%Y%m%d-%H%M%S)-$$.log"
set +e
"$ROOT/.venv-OpenClow/bin/python" -u "$ROOT/OpenClaw_experiment.py" batch "$@" 2>&1 | tee "$LOG"
statuses=("${PIPESTATUS[@]}")
set -e
if [[ "${statuses[0]}" -ne 0 ]]; then exit "${statuses[0]}"; fi
exit "${statuses[1]}"
