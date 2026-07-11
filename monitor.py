"""
Linux System Health Monitor with Auto-Remediation
---------------------------------------------------
An SRE-style tool that checks CPU, memory, disk, and process health.
If it finds a problem it knows how to fix, it fixes it automatically.
If not, it logs an alert for a human to check.

Author: <YOUR NAME>
"""

import psutil
import os
import time
import datetime
import glob

# ---------- CONFIG (change these thresholds to whatever makes sense) ----------
CPU_THRESHOLD = 85          # percent
MEMORY_THRESHOLD = 85       # percent
DISK_THRESHOLD = 0        # percent
LOG_FILE = "health_monitor.log"
WATCHED_PROCESS = None      # e.g. "nginx" -- set to a process name to watch, or leave None
OLD_LOG_DIR = "/tmp/sre_demo_logs"  # folder we auto-clean if disk is full (safe demo folder)
OLD_LOG_AGE_DAYS = 7


def log_event(message, level="INFO"):
    """Writes a timestamped line to the log file AND prints it to screen."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] [{level}] {message}"
    print(line)
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")


def check_cpu():
    cpu_percent = psutil.cpu_percent(interval=1)
    if cpu_percent > CPU_THRESHOLD:
        log_event(f"HIGH CPU USAGE DETECTED: {cpu_percent}% (threshold {CPU_THRESHOLD}%)", "WARNING")
        top_process = max(psutil.process_iter(['name', 'cpu_percent']),
                           key=lambda p: p.info['cpu_percent'], default=None)
        if top_process:
            log_event(f"Top CPU consumer: {top_process.info['name']} "
                      f"({top_process.info['cpu_percent']}%)", "WARNING")
    else:
        log_event(f"CPU OK: {cpu_percent}%")
    return cpu_percent


def check_memory():
    mem = psutil.virtual_memory()
    if mem.percent > MEMORY_THRESHOLD:
        log_event(f"HIGH MEMORY USAGE DETECTED: {mem.percent}% "
                  f"(threshold {MEMORY_THRESHOLD}%)", "WARNING")
    else:
        log_event(f"Memory OK: {mem.percent}%")
    return mem.percent


def check_disk_and_remediate():
    disk = psutil.disk_usage('/')
    if disk.percent > DISK_THRESHOLD:
        log_event(f"HIGH DISK USAGE DETECTED: {disk.percent}% "
                  f"(threshold {DISK_THRESHOLD}%) — attempting auto-remediation", "WARNING")
        remediate_disk_space()
    else:
        log_event(f"Disk OK: {disk.percent}%")
    return disk.percent


def remediate_disk_space():
    """
    Auto-remediation demo: deletes old files from a SAFE demo folder
    (not real system logs, so it's safe to run anywhere).
    In a real production tool this would target actual log rotation dirs.
    """
    if not os.path.exists(OLD_LOG_DIR):
        log_event("No demo log directory found, nothing to clean.")
        return

    cutoff = time.time() - (OLD_LOG_AGE_DAYS * 86400)
    deleted_count = 0
    for filepath in glob.glob(f"{OLD_LOG_DIR}/*.log"):
        if os.path.getmtime(filepath) < cutoff:
            os.remove(filepath)
            deleted_count += 1

    log_event(f"AUTO-REMEDIATION: Deleted {deleted_count} old log file(s) "
              f"from {OLD_LOG_DIR}", "ACTION")


def check_watched_process():
    """If you set WATCHED_PROCESS, this checks it's alive and 'restarts' it (demo)."""
    if not WATCHED_PROCESS:
        return
    running = any(p.name() == WATCHED_PROCESS for p in psutil.process_iter(['name']))
    if running:
        log_event(f"Process '{WATCHED_PROCESS}' is running OK.")
    else:
        log_event(f"Process '{WATCHED_PROCESS}' is DOWN! Attempting restart...", "CRITICAL")
        # In real life you'd do: os.system(f"systemctl restart {WATCHED_PROCESS}")
        log_event(f"AUTO-REMEDIATION: Restart command issued for '{WATCHED_PROCESS}'", "ACTION")


def run_health_check():
    log_event("---- Starting health check cycle ----")
    check_cpu()
    check_memory()
    check_disk_and_remediate()
    check_watched_process()
    log_event("---- Health check cycle complete ----\n")


if __name__ == "__main__":
    run_health_check()