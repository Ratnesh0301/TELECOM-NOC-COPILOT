import json
import os
from datetime import datetime
from config.settings import settings


def _load_alarms() -> list:
    with open(os.path.join(settings.data_dir, "sample_alarms.json")) as f:
        return json.load(f)


def get_active_alarms(
    device_type: str = None,
    severity: str = None,
    site: str = None,
) -> dict:
    """Fetch active alarms from NMS, optionally filtered by device_type, severity, or site."""
    alarms = [a for a in _load_alarms() if a["status"] == "ACTIVE"]

    if device_type:
        alarms = [a for a in alarms if a["device_type"].lower() == device_type.lower()]
    if severity:
        alarms = [a for a in alarms if a["severity"].upper() == severity.upper()]
    if site:
        alarms = [a for a in alarms if a["site"].lower() == site.lower()]

    severity_counts: dict = {}
    type_counts: dict = {}
    for a in alarms:
        severity_counts[a["severity"]] = severity_counts.get(a["severity"], 0) + 1
        type_counts[a["device_type"]] = type_counts.get(a["device_type"], 0) + 1

    return {
        "total_active": len(alarms),
        "severity_counts": severity_counts,
        "device_type_counts": type_counts,
        "alarms": alarms,
    }


def get_alarm_details(alarm_id: str) -> dict:
    """Get full details of a specific alarm by its ID."""
    for alarm in _load_alarms():
        if alarm["alarm_id"] == alarm_id:
            return {"found": True, "alarm": alarm}
    return {"found": False, "alarm_id": alarm_id, "error": "Alarm not found"}


def get_alarm_history(device_name: str, hours: int = 24) -> dict:
    """Get alarm history for a specific device in the last N hours."""
    device_alarms = [a for a in _load_alarms() if a["device_name"] == device_name]
    return {
        "device": device_name,
        "hours_queried": hours,
        "alarm_count": len(device_alarms),
        "alarms": device_alarms,
    }


def get_alarm_count_by_severity() -> dict:
    """Count all active alarms grouped by severity level."""
    counts: dict = {}
    total = 0
    for a in _load_alarms():
        if a["status"] == "ACTIVE":
            counts[a["severity"]] = counts.get(a["severity"], 0) + 1
            total += 1
    return {"severity_distribution": counts, "total_active": total}


def acknowledge_alarm(alarm_id: str, comment: str) -> dict:
    """Acknowledge an alarm in NMS."""
    return {
        "success": True,
        "alarm_id": alarm_id,
        "acknowledged_at": datetime.utcnow().isoformat() + "Z",
        "acknowledged_by": "NOC-Copilot",
        "comment": comment,
    }
