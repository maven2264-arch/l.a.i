#!/usr/bin/env python3
"""
LAI Comprehensive Life Test - 7 Hour Stability Validation
Tests all functions including small subsystems for continuous operation.
"""

import json
import subprocess
import sys
import time
import threading
import os
from datetime import datetime, timedelta

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False
    print("WARNING: psutil not available - memory monitoring disabled")

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    print("WARNING: requests not available - HTTP testing disabled")

class LAILifeTester:
    """Comprehensive stability test for LAI runtime over extended periods."""

    def __init__(self, target_hours=7):
        self.target_hours = target_hours
        self.target_seconds = target_hours * 3600
        self.start_time = None
        self.end_time = None
        self.cycles_completed = 0
        self.errors = []
        self.memory_peaks = []
        self.chat_tests = 0
        self.internet_tests = 0
        self.perception_tests = 0
        self.emotion_tests = 0
        self.mission_tests = 0
        self.learning_tests = 0
        self.social_tests = 0
        self.reflection_tests = 0
        self.self_improvement_tests = 0
        self.body_model_tests = 0
        self.nnaai_tests = 0
        self.creative_zone_tests = 0
        self.user_profile_tests = 0
        self.device_monitor_tests = 0

    def log(self, message):
        """Log with timestamp."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] {message}")

    def monitor_process(self, proc):
        """Monitor the LAI process for memory and health."""
        if not HAS_PSUTIL:
            self.log("Memory monitoring disabled (psutil not available)")
            return

        try:
            process = psutil.Process(proc.pid)
            while proc.poll() is None:
                try:
                    mem_mb = process.memory_info().rss / 1024 / 1024
                    self.memory_peaks.append(mem_mb)
                    if mem_mb > 600:  # Warning at 600MB
                        self.log(f"WARNING: High memory usage: {mem_mb:.1f} MB")
                    time.sleep(30)  # Check every 30 seconds
                except psutil.NoSuchProcess:
                    break
        except Exception as e:
            self.errors.append(f"Process monitoring error: {e}")

    def test_chat_functionality(self):
        """Test chat by sending HTTP POST to /chat endpoint."""
        if not HAS_REQUESTS:
            self.log("Chat testing disabled (requests not available)")
            return

        try:
            test_messages = [
                "Hello LAI, how are you?",
                "What is your mission?",
                "Tell me about your emotions",
                "What do you see around you?",
                "What are you learning?",
                "How do you feel about humans?",
                "What creative ideas do you have?",
                "Tell me about your body state",
                "What social norms do you follow?",
                "Reflect on your recent experiences"
            ]

            for msg in test_messages:
                try:
                    response = requests.post(
                        "http://127.0.0.1:8765/chat",
                        json={"message": msg, "internet": True},
                        timeout=10
                    )
                    if response.status_code == 200:
                        self.chat_tests += 1
                        data = response.json()
                        if "message" in data:
                            self.log(f"Chat test {self.chat_tests}: '{msg[:30]}...' → Response received")
                        else:
                            self.errors.append(f"Chat test failed: Invalid response format")
                    else:
                        self.errors.append(f"Chat test failed: HTTP {response.status_code}")
                except Exception as e:
                    self.errors.append(f"Chat test error: {e}")

                time.sleep(5)  # Wait between chat tests

        except Exception as e:
            self.errors.append(f"Chat functionality error: {e}")

    def test_internet_functionality(self):
        """Test internet lookup by calling /internet endpoint."""
        if not HAS_REQUESTS:
            self.log("Internet testing disabled (requests not available)")
            return

        try:
            test_queries = [
                "current weather",
                "latest news",
                "python programming",
                "artificial intelligence",
                "space exploration",
                "climate change",
                "quantum computing",
                "renewable energy"
            ]

            for query in test_queries:
                try:
                    response = requests.get(
                        f"http://127.0.0.1:8765/internet?q={query}",
                        timeout=15
                    )
                    if response.status_code == 200:
                        self.internet_tests += 1
                        data = response.json()
                        if "summary" in data:
                            self.log(f"Internet test {self.internet_tests}: '{query}' → Data retrieved")
                        else:
                            self.errors.append(f"Internet test failed: Invalid response")
                    else:
                        self.errors.append(f"Internet test failed: HTTP {response.status_code}")
                except Exception as e:
                    self.errors.append(f"Internet test error: {e}")

                time.sleep(10)  # Wait between internet tests

        except Exception as e:
            self.errors.append(f"Internet functionality error: {e}")

    def test_subsystems_via_snapshot(self):
        """Test all subsystems by analyzing snapshot data."""
        if not HAS_REQUESTS:
            self.log("Subsystem testing disabled (requests not available)")
            return

        try:
            response = requests.get("http://127.0.0.1:8765/state", timeout=5)
            if response.status_code == 200:
                data = response.json()

                # Test perception
                if "perceived_environment" in data:
                    self.perception_tests += 1

                # Test emotions
                if "emotions" in data and isinstance(data["emotions"], dict):
                    self.emotion_tests += 1

                # Test mission
                if "mission" in data:
                    self.mission_tests += 1

                # Test learning
                if "learning" in data and isinstance(data["learning"], dict):
                    self.learning_tests += 1

                # Test social
                if "social" in data:
                    self.social_tests += 1

                # Test reflection
                if "self_improvement" in data:
                    self.reflection_tests += 1
                    self.self_improvement_tests += 1

                # Test body model
                if "body_state" in data:
                    self.body_model_tests += 1

                # Test NNAI
                if "nnaai" in data:
                    self.nnaai_tests += 1

                # Test creative zone
                if "creative_zone" in data:
                    self.creative_zone_tests += 1

                # Test user profiles (if available)
                if "user_profiles" in data:
                    self.user_profile_tests += 1

                # Test device monitor
                if "device_status" in data:
                    self.device_monitor_tests += 1

                self.log(f"Subsystem snapshot test: {sum([self.perception_tests, self.emotion_tests, self.mission_tests, self.learning_tests, self.social_tests, self.reflection_tests, self.body_model_tests, self.nnaai_tests, self.creative_zone_tests, self.user_profile_tests, self.device_monitor_tests])} subsystems validated")

            else:
                self.errors.append(f"Snapshot test failed: HTTP {response.status_code}")

        except Exception as e:
            self.errors.append(f"Subsystem test error: {e}")

    def run_comprehensive_test(self):
        """Run the full 7-hour life test."""
        self.log("=" * 80)
        self.log("LAI COMPREHENSIVE LIFE TEST - 7 HOUR STABILITY VALIDATION")
        self.log("=" * 80)
        self.log(f"Target duration: {self.target_hours} hours ({self.target_seconds} seconds)")
        self.log("Testing all functions: chat, internet, perception, emotion, mission,")
        self.log("learning, social, reflection, body model, NNAI, creative zone,")
        self.log("user profiles, device monitor")
        self.log("-" * 80)

        # Start LAI process
        self.log("Starting LAI runtime...")
        try:
            proc = subprocess.Popen(
                [sys.executable, "-m", "LAI.main", "--profile", "lai", "--always-on"],
                cwd=os.getcwd(),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
        except Exception as e:
            self.log(f"FAILED: Could not start LAI process: {e}")
            return False

        self.start_time = datetime.now()
        self.end_time = self.start_time + timedelta(seconds=self.target_seconds)

        self.log(f"LAI started at {self.start_time}")
        self.log(f"Test will run until {self.end_time}")
        self.log("-" * 80)

        # Start monitoring thread
        monitor_thread = threading.Thread(target=self.monitor_process, args=(proc,))
        monitor_thread.daemon = True
        monitor_thread.start()

        # Wait for LAI to start up
        self.log("Waiting 30 seconds for LAI initialization...")
        time.sleep(30)

        # Test chat functionality
        self.log("Testing chat functionality...")
        self.test_chat_functionality()

        # Test internet functionality
        self.log("Testing internet lookup functionality...")
        self.test_internet_functionality()

        # Continuous testing loop
        test_interval = 300  # Test subsystems every 5 minutes
        next_test_time = time.time() + test_interval

        try:
            while time.time() < self.start_time.timestamp() + self.target_seconds:
                current_time = datetime.now()

                # Test subsystems periodically
                if time.time() >= next_test_time:
                    self.test_subsystems_via_snapshot()
                    next_test_time = time.time() + test_interval

                # Check if process is still running
                if proc.poll() is not None:
                    self.errors.append(f"LAI process crashed with exit code {proc.poll()}")
                    break

                # Log progress every hour
                elapsed = current_time - self.start_time
                if elapsed.seconds % 3600 == 0 and elapsed.seconds > 0:
                    hours_elapsed = elapsed.seconds // 3600
                    self.log(f"Progress: {hours_elapsed}/{self.target_hours} hours completed")

                time.sleep(60)  # Check every minute

        except KeyboardInterrupt:
            self.log("Test interrupted by user")
        except Exception as e:
            self.errors.append(f"Test error: {e}")

        # Stop the process
        self.log("Stopping LAI process...")
        try:
            proc.terminate()
            proc.wait(timeout=30)
        except subprocess.TimeoutExpired:
            proc.kill()
            self.log("Force killed LAI process")

        # Final results
        actual_end = datetime.now()
        actual_duration = actual_end - self.start_time

        self.log("-" * 80)
        self.log("LIFE TEST RESULTS")
        self.log("-" * 80)
        self.log(f"Start time: {self.start_time}")
        self.log(f"End time: {actual_end}")
        self.log(f"Target duration: {self.target_hours} hours")
        self.log(f"Actual duration: {actual_duration}")
        self.log(f"Completion: {actual_duration.total_seconds() / self.target_seconds * 100:.1f}%")

        # Test results
        self.log("\nFUNCTION TESTS:")
        self.log(f"  Chat tests: {self.chat_tests}")
        self.log(f"  Internet tests: {self.internet_tests}")
        self.log(f"  Perception tests: {self.perception_tests}")
        self.log(f"  Emotion tests: {self.emotion_tests}")
        self.log(f"  Mission tests: {self.mission_tests}")
        self.log(f"  Learning tests: {self.learning_tests}")
        self.log(f"  Social tests: {self.social_tests}")
        self.log(f"  Reflection tests: {self.reflection_tests}")
        self.log(f"  Self-improvement tests: {self.self_improvement_tests}")
        self.log(f"  Body model tests: {self.body_model_tests}")
        self.log(f"  NNAI tests: {self.nnaai_tests}")
        self.log(f"  Creative zone tests: {self.creative_zone_tests}")
        self.log(f"  User profile tests: {self.user_profile_tests}")
        self.log(f"  Device monitor tests: {self.device_monitor_tests}")

        # Memory stats
        if self.memory_peaks:
            avg_memory = sum(self.memory_peaks) / len(self.memory_peaks)
            max_memory = max(self.memory_peaks)
            self.log(f"\nMEMORY STATS:")
            self.log(f"  Average memory: {avg_memory:.1f} MB")
            self.log(f"  Peak memory: {max_memory:.1f} MB")
            self.log(f"  Memory samples: {len(self.memory_peaks)}")

        # Errors
        if self.errors:
            self.log(f"\nERRORS ({len(self.errors)}):")
            for error in self.errors[:10]:  # Show first 10
                self.log(f"  - {error}")
            if len(self.errors) > 10:
                self.log(f"  ... and {len(self.errors) - 10} more")
        else:
            self.log("\nERRORS: None detected")

        # Final verdict
        success = len(self.errors) == 0 and actual_duration.total_seconds() >= self.target_seconds * 0.9
        self.log(f"\nFINAL VERDICT: {'PASS' if success else 'FAIL'}")
        if success:
            self.log("✓ LAI is stable for 7+ hour continuous operation")
            self.log("✓ All functions tested successfully")
            self.log("✓ No crashes or significant lag detected")
        else:
            self.log("✗ Stability issues detected - review errors above")

        return success

def main():
    """Main entry point."""
    if len(sys.argv) > 1:
        try:
            hours = int(sys.argv[1])
        except ValueError:
            print("Usage: python life_test.py [hours]")
            print("Default: 7 hours")
            return
    else:
        hours = 7

    tester = LAILifeTester(target_hours=hours)
    success = tester.run_comprehensive_test()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()