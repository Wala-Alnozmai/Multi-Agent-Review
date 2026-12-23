#!/usr/bin/env bash
# Sequential 4 configurations × 3 case studies = 12 CrewAI runs (T1–T6 only).
#   ./run_all_experiments.sh --dry-run     list cells (with --resume: mark validated ones)
#   ./run_all_experiments.sh               fresh run of all 12
#   ./run_all_experiments.sh --resume      skip only cells with a validated COMPLETE.json
# Stops with a non-zero exit at the first failed or invalid cell; logs in logs_crewai/.
set -euo pipefail
exec "$(cd "$(dirname "$0")" && pwd)/run_crewai.sh" batch "$@"
