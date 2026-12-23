#!/bin/bash
# Re-run C3 with orchestrator mode enabled (4 case studies)

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Activate venv
source ../.venv/bin/activate
echo "✓ Virtual environment activated"

# Case study list
CASES=(
    "cs1_ucras"
    "cs2_shems"
    "cs3_pllrs"
    "cs4_ckms"
)

CONFIG="c3_heterogeneous_controller"
SEED=1
START_TIME=$(date +%s)

echo ""
echo "=========================================="
echo "🚀 C3 ORCHESTRATOR RE-RUN (CORRECTED)"
echo "=========================================="
echo "   Configuration: C3 (Heterogeneous + Orchestrator)"
echo "   Case Studies: 4"
echo "   Seed: $SEED"
echo "   Ollama: 127.0.0.1:11439"
echo "   orchestrator_mode: TRUE ✅"
echo "   fail_fast: false"
echo "=========================================="
echo ""

CURRENT_RUN=0

for case in "${CASES[@]}"; do
    CURRENT_RUN=$((CURRENT_RUN + 1))
    
    echo ""
    echo "=========================================="
    echo "📍 C3 Orchestrator Run $CURRENT_RUN/4"
    echo "=========================================="
    echo "   Config: $CONFIG"
    echo "   Case: $case"
    echo "   Started: $(date '+%H:%M:%S')"
    echo "=========================================="
    echo ""
    
    # Run the experiment
    cd pipeline
    python -m maspipe.cli run \
        --config "$CONFIG" \
        --case "../case_studies/$case" \
        --seed $SEED
    
    EXIT_CODE=$?
    cd ..
    
    if [ $EXIT_CODE -eq 0 ]; then
        echo "✅ $CONFIG × $case completed successfully"
    else
        echo "❌ $CONFIG × $case failed with exit code $EXIT_CODE"
        echo "   Continuing with remaining runs..."
    fi
    
    # Progress update
    ELAPSED=$(($(date +%s) - START_TIME))
    MINS=$((ELAPSED / 60))
    SECS=$((ELAPSED % 60))
    echo "   Elapsed: ${MINS}m ${SECS}s"
    echo ""
done

# Final summary
END_TIME=$(date +%s)
TOTAL_ELAPSED=$((END_TIME - START_TIME))
TOTAL_MINS=$((TOTAL_ELAPSED / 60))
TOTAL_SECS=$((TOTAL_ELAPSED % 60))

echo ""
echo "=========================================="
echo "✅ C3 ORCHESTRATOR RE-RUN COMPLETE"
echo "=========================================="
echo "   Total runs: 4"
echo "   Total time: ${TOTAL_MINS}m ${TOTAL_SECS}s"
echo "   Finished: $(date '+%Y-%m-%d %H:%M:%S')"
echo "=========================================="
echo ""
echo "NOTE: C3 now uses HADES-style orchestrator"
echo "      (previously used old post-production controller)"
echo ""
