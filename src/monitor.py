import os
import json
from datetime import datetime
from workday_client import WorkdayClient
from claude_analyzer import ClaudeAnalyzer
from teams_notifier import TeamsNotifier

already_alerted = set()

def run_health_check():
    print(f"\n{'='*50}")
    print(f"[Monitor] Running check at {datetime.now()}")
    print(f"{'='*50}")

    workday = WorkdayClient()
    claude  = ClaudeAnalyzer()
    teams   = TeamsNotifier()

    failed_runs = workday.get_failed_runs()

    if not failed_runs:
        print("[Monitor] No failures. Sending all-clear.")
        teams.send_all_clear()
        log_event("ALL_CLEAR", {}, "No failures found.")
        return

    for run in failed_runs:
        alert_key = f"{run['integration_name']}_{run['initiated_on']}"
        if alert_key in already_alerted:
            print(f"[Monitor] Already alerted: {alert_key} — skipping.")
            continue
        diagnosis = claude.analyze_failure(run)
        teams.send_alert(run, diagnosis)
        already_alerted.add(alert_key)
        log_event("FAILURE_DETECTED", run, diagnosis)

    print("[Monitor] Health check complete.")

def log_event(event_type, run_data, diagnosis):
    os.makedirs("logs", exist_ok=True)
    log_file = "logs/monitor_log.json"
    try:
        with open(log_file, "r") as f:
            logs = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        logs = []
    logs.append({
        "timestamp":  datetime.now().isoformat(),
        "event_type": event_type,
        "run_data":   run_data,
        "diagnosis":  diagnosis
    })
    with open(log_file, "w") as f:
        json.dump(logs, f, indent=2)