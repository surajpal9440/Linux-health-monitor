"""
Simulates a disk-space problem so you can DEMO the monitor's
auto-remediation feature live (in an interview, a video, or a screenshot).

Run this first, then run monitor.py and watch it detect + clean up
the fake old log files automatically.
"""

import os
import time

DEMO_DIR = "/tmp/sre_demo_logs"

def create_fake_old_logs():
    os.makedirs(DEMO_DIR, exist_ok=True)
    old_time = time.time() - (10 * 86400)  # 10 days old

    for i in range(5):
        filepath = os.path.join(DEMO_DIR, f"old_app_{i}.log")
        with open(filepath, "w") as f:
            f.write("Fake old log content for demo purposes.\n" * 100)
        os.utime(filepath, (old_time, old_time))

    print(f"Created 5 fake 'old' log files in {DEMO_DIR}")
    print("Now run: python3 monitor.py")


if __name__ == "__main__":
    create_fake_old_logs()
