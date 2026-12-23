#!/usr/bin/env bash
# CrewAI experiment entry point (single run, preflight, validate, batch).
#   ./run_crewai.sh preflight
#   ./run_crewai.sh run --config c1_homogeneous --case cs1_ucras --seed 1
#   ./run_crewai.sh validate --run results_crewai/<config>/<case>/<run>
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
export OLLAMA_HOST=127.0.0.1:11439
export OTEL_SDK_DISABLED=true CREWAI_TELEMETRY_ENABLED=false CREWAI_DISABLE_TELEMETRY=true
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONPATH
if [[ ! -x "$ROOT/.venv-crewai/bin/python" ]]; then
  echo "Missing .venv-crewai; run ./setup_crewai.sh first." >&2; exit 2
fi
curl --fail --silent --show-error --max-time 15 "http://$OLLAMA_HOST/api/tags" >/dev/null \
  || { echo "Ollama not reachable at $OLLAMA_HOST" >&2; exit 2; }
mkdir -p "$ROOT/logs_crewai"
LOG="$ROOT/logs_crewai/${1:-cmd}-$(date +%Y%m%d-%H%M%S).log"
echo "log: $LOG"
"$ROOT/.venv-crewai/bin/python" -u "$ROOT/crewai_experiment.py" "$@" 2>&1 | tee "$LOG"
