#!/usr/bin/env python3
"""Quick stability check - test past the original crash window (25-35s)."""

import subprocess
import sys
import time
import threading

class TimeoutMonitor:
    def __init__(self, timeout_sec):
        self.timeout = timeout_sec
        self.start_time = time.time()
        
    def check(self):
        elapsed = time.time() - self.start_time
        if elapsed > self.timeout:
            return False, elapsed
        return True, elapsed

def run_quick_test():
    """Run 25 cycles (37.5 seconds at 1.5s intervals) to pass original crash window."""
    print("=" * 70)
    print("LAI STABILITY TEST - CRASH WINDOW VALIDATION")
    print("=" * 70)
    print("Original issue: Crashed after 25-35 seconds")
    print("Test target: 25 cycles at 1.5s interval = 37.5 seconds (past crash window)")
    print("-" * 70)
    
    monitor = TimeoutMonitor(50)  # 50 second timeout
    
    try:
        proc = subprocess.Popen(
            [sys.executable, "-m", "LAI.main", "--profile", "lai", "--always-on", "--max-cycles", "25"],
            cwd=".",
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        
        cycle_count = 0
        last_cycle = 0
        
        for line in iter(proc.stdout.readline, ''):
            if not line:
                break
                
            sys.stdout.write(line)
            sys.stdout.flush()
            
            # Track cycles
            if "Completed cycle" in line:
                try:
                    cycle_num = int(line.split("cycle")[1].split()[0])
                    cycle_count = cycle_num
                    elapsed_sec = (cycle_num * 1.5) - 0.5
                    if cycle_num % 5 == 0 or cycle_num == 1:
                        print(f"  >>> Cycle {cycle_num}: {elapsed_sec:.1f}s elapsed (past crash window: {elapsed_sec > 35})")
                except:
                    pass
        
        # Wait for process
        returncode = proc.wait()
        elapsed = monitor.check()[1]
        
        print("-" * 70)
        print(f"Test completed:")
        print(f"  - Final cycles: {cycle_count}/25")
        print(f"  - Elapsed time: {elapsed:.1f} seconds")
        print(f"  - Process exit code: {returncode}")
        
        if returncode == 0 and cycle_count >= 25:
            print(f"\n✓ SUCCESS: LAI ran 25 cycles (~37.5s) without crashing!")
            print(f"  Original crash window (25-35s) was PASSED")
            return True
        else:
            print(f"\n✗ FAILED: Process exited with code {returncode} at cycle {cycle_count}")
            return False
            
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        return False

if __name__ == "__main__":
    success = run_quick_test()
    sys.exit(0 if success else 1)
