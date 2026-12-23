#!/usr/bin/env bash
# Superseded. The original version sourced a missing ../../.venv, ran without
# pipefail (failed runs reported as completed) and never set OLLAMA_HOST.
# Original kept at .pre_fairness_fix/run_all_fresh.sh. Use run_all_experiments.sh.
set -euo pipefail
exec "$(cd "$(dirname "$0")" && pwd)/run_all_experiments.sh" "$@"
