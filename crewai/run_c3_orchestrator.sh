#!/usr/bin/env bash
# Superseded (original sourced a missing ../.venv and lacked pipefail/OLLAMA_HOST).
# Original kept in .pre_fairness_fix/run_c3_orchestrator.sh. Runs c3_heterogeneous_controller on CS1–CS4 sequentially; stops on first failure.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
for case in cs1_ucras cs2_shems cs4_ckms; do
  "$ROOT/run_crewai.sh" run --config c3_heterogeneous_controller --case "$case" --seed 1
done
