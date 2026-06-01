#!/usr/bin/env python3
"""Stability test script for LAI runtime."""

import subprocess
import sys
import time

def run_stability_test():
    """Run LAI for 100 cycles to test stability."""
    print("Starting LAI stability test (100 cycles)...")
    print("Cycle interval: 1.5s - Expected duration: ~150 seconds")
    print("-" * 60)
    
    start_time = time.time()
    try:
        result = subprocess.run(
            [sys.executable, "-m", "LAI.main", "--profile", "lai", "--always-on", "--max-cycles", "100"],
            cwd=".",
            capture_output=False,
            text=True,
            timeout=180
        )
        elapsed = time.time() - start_time
        print("-" * 60)
        print(f"Test completed successfully in {elapsed:.1f} seconds")
        print(f"Exit code: {result.returncode}")
        if result.returncode == 0:
            print("✓ STABILITY TEST PASSED: 100 cycles completed without crashes")
            return True
        else:
            print("✗ Test failed with non-zero exit code")
            return False
    except subprocess.TimeoutExpired:
        elapsed = time.time() - start_time
        print(f"✗ Test timed out after {elapsed:.1f} seconds")
        return False
    except Exception as e:
        print(f"✗ Test error: {e}")
        return False

if __name__ == "__main__":
    success = run_stability_test()
    sys.exit(0 if success else 1)
