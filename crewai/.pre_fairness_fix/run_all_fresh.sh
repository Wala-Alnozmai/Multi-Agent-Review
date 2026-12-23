#!/bin/bash
# Fresh run of all 16 controlleragent experiments with 6-task pipeline
# C1-C4 × CS1-CS4 = 16 total runs

set -e

cd "$(dirname "$0")/pipeline"
source ../../.venv/bin/activate

CONFIGS=("c1_homogeneous" "c2_heterogeneous" "c3_heterogeneous_controller" "c4_homogeneous_controller")
CASES=("cs1_ucras" "cs2_shems" "cs3_pllrs" "cs4_ckms")

LOGFILE="../experiment_run_$(date +%Y%m%d_%H%M%S).log"

echo "=========================================================" | tee -a "$LOGFILE"
echo "controlleragent: Full Fresh Run - 6-Task Pipeline" | tee -a "$LOGFILE"
echo "Started: $(date)" | tee -a "$LOGFILE"
echo "=========================================================" | tee -a "$LOGFILE"
echo "" | tee -a "$LOGFILE"

total=16
count=0
failed=0

for config in "${CONFIGS[@]}"; do
  for case in "${CASES[@]}"; do
    count=$((count + 1))
    echo "" | tee -a "$LOGFILE"
    echo "=========================================================" | tee -a "$LOGFILE"
    echo "[$count/$total] Running: $config × $case" | tee -a "$LOGFILE"
    echo "Started: $(date)" | tee -a "$LOGFILE"
    echo "=========================================================" | tee -a "$LOGFILE"
    
    if python -m maspipe.cli run --config "$config" --case "$case" --seed 1 2>&1 | tee -a "$LOGFILE"; then
      echo "" | tee -a "$LOGFILE"
      echo "✅ [$count/$total] COMPLETED: $config × $case" | tee -a "$LOGFILE"
      echo "Finished: $(date)" | tee -a "$LOGFILE"
    else
      echo "" | tee -a "$LOGFILE"
      echo "❌ [$count/$total] FAILED: $config × $case" | tee -a "$LOGFILE"
      echo "Finished: $(date)" | tee -a "$LOGFILE"
      failed=$((failed + 1))
    fi
  done
done

echo "" | tee -a "$LOGFILE"
echo "=========================================================" | tee -a "$LOGFILE"
echo "FINAL SUMMARY" | tee -a "$LOGFILE"
echo "=========================================================" | tee -a "$LOGFILE"
echo "Total experiments: $total" | tee -a "$LOGFILE"
echo "Completed: $((total - failed))" | tee -a "$LOGFILE"
echo "Failed: $failed" | tee -a "$LOGFILE"
echo "Finished: $(date)" | tee -a "$LOGFILE"
echo "=========================================================" | tee -a "$LOGFILE"

if [ $failed -eq 0 ]; then
  echo "" | tee -a "$LOGFILE"
  echo "Generating final report..." | tee -a "$LOGFILE"
  python -m maspipe.cli report 2>&1 | tee -a "$LOGFILE"
  echo "" | tee -a "$LOGFILE"
  echo "✅ All experiments completed successfully!" | tee -a "$LOGFILE"
  echo "Results: pipeline/results/" | tee -a "$LOGFILE"
  echo "Log: $LOGFILE" | tee -a "$LOGFILE"
  exit 0
else
  echo "" | tee -a "$LOGFILE"
  echo "⚠️  Some experiments failed. Check log: $LOGFILE" | tee -a "$LOGFILE"
  exit 1
fi
