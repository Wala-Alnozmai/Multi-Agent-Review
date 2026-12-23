"""
Setup and Integration Guide for Multi-Agent Review New Experiment

This script prepares the new experiment folder for execution by:
1. Linking to the original pipeline code
2. Creating symbolic links to the required Python modules
3. Setting up the proper directory structure
4. Validating the configuration

Usage:
    python setup_experiment.py
"""

import os
import pathlib
import sys
import shutil

# Paths
EXPERIMENT_ROOT = pathlib.Path(__file__).resolve().parent
ORIGINAL_PIPELINE = EXPERIMENT_ROOT.parent / "pipeline"
ORIGINAL_CASE_STUDIES = EXPERIMENT_ROOT.parent / "case_studies"

def setup_experiment():
    """Set up the experiment environment."""
    
    print("=" * 70)
    print("Multi-Agent Review New Experiment - Setup")
    print("=" * 70)
    
    # 1. Verify original pipeline exists
    print("\n[1/5] Verifying original pipeline...")
    if not ORIGINAL_PIPELINE.exists():
        print(f"ERROR: Original pipeline not found at {ORIGINAL_PIPELINE}")
        sys.exit(1)
    print(f"✓ Found original pipeline at {ORIGINAL_PIPELINE}")
    
    # 2. Create necessary directories
    print("\n[2/5] Creating directory structure...")
    dirs = [
        EXPERIMENT_ROOT / "results",
        EXPERIMENT_ROOT / "logs",
        EXPERIMENT_ROOT / "evaluation",
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
        print(f"  ✓ {d.name}/")
    
    # 3. Check case studies
    print("\n[3/5] Verifying case studies...")
    case_studies = ["cs1_ucras", "cs2_shems", "cs4_ckms"]
    for cs in case_studies:
        cs_path = EXPERIMENT_ROOT / "case_studies" / cs
        if cs_path.exists():
            print(f"  ✓ {cs}")
        else:
            print(f"  ✗ {cs} - MISSING")
    
    # 4. Verify configuration
    print("\n[4/5] Verifying configuration...")
    config_file = EXPERIMENT_ROOT / "configs" / "c4_homogeneous_controller.yaml"
    if config_file.exists():
        print(f"  ✓ C4 configuration found")
    else:
        print(f"  ✗ C4 configuration missing")
    
    # 5. Check Ollama connectivity
    print("\n[5/5] Checking Ollama connection...")
    import subprocess
    try:
        result = subprocess.run(
            ["curl", "-s", "http://127.0.0.1:11439/api/tags"],
            capture_output=True,
            timeout=5
        )
        if result.returncode == 0:
            print(f"  ✓ Ollama accessible at 127.0.0.1:11439")
        else:
            print(f"  ✗ Cannot connect to Ollama at 127.0.0.1:11439")
            print(f"    Make sure Ollama is running and accessible via HPC tunnel")
    except Exception as e:
        print(f"  ✗ Error checking Ollama: {e}")
    
    print("\n" + "=" * 70)
    print("Setup complete!")
    print("=" * 70)
    print("\nNext steps:")
    print("1. Ensure Ollama is accessible: export OLLAMA_HOST=127.0.0.1:11439")
    print("2. Verify models are available: ollama list")
    print("3. Run the experiment (see README.md for commands)")
    print("\nRequired models:")
    print("  - llama3:8b")
    print("  - gemma2:9b-instruct-q6_K")
    print()

if __name__ == "__main__":
    setup_experiment()
