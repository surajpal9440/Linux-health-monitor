# Linux System Health Monitor with Auto-Remediation

A lightweight SRE-style tool that continuously monitors a Linux system's
CPU, memory, and disk usage, logs findings, and automatically remediates
common issues (like disk space filling up) without human intervention.

## Why I built this

Site Reliability Engineers spend a lot of time doing the same thing
manually: noticing a server is unhealthy, figuring out why, and fixing it.
This project automates that loop for a few common, well-understood
failure patterns.

## What it does

1. Checks CPU usage and identifies the top CPU-consuming process
2. Checks memory usage
3. Checks disk usage, and automatically deletes old log files if it
   crosses a threshold (real auto-remediation, not just an alert)
4. Checks if a critical process is alive
5. Logs everything with timestamps to health_monitor.log

## How to run it
pip install psutil
python3 monitor.py

## Simulate a problem to see auto-remediation in action
python3 simulate_problem.py
python3 monitor.py

## Tech used

- Python 3
- psutil (reads live system stats: CPU, memory, disk, processes)
- cron (for scheduling automatic runs every few minutes in production)

## How this connects to SRE work

This mirrors the core SRE loop: Monitor -> Detect anomaly -> Diagnose
root cause -> Auto-remediate if possible -> Log everything for review.
