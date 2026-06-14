import json
import os
from config.settings import settings


def _load_logs() -> list:
    with open(os.path.join(settings.data_dir, "sample_logs.json")) as f:
        return json.load(f)


def get_device_logs(
    device_name: str,
    log_type: str = "syslog",
    minutes: int = 30,
) -> dict:
    """Get recent logs from a specific device."""
    logs = _load_logs()
    filtered = [
        l for l in logs
        if l["device_name"] == device_name
        and (log_type == "all" or l.get("log_type", "syslog") == log_type)
    ]
    return {
        "device": device_name,
        "log_type": log_type,
        "minutes_queried": minutes,
        "log_count": len(filtered),
        "logs": filtered[-25:],
    }


def search_logs(keyword: str, device_name: str = None, hours: int = 1) -> dict:
    """Search all device logs for a keyword."""
    kw = keyword.lower()
    matches = [
        l for l in _load_logs()
        if kw in l["message"].lower()
        and (device_name is None or l["device_name"] == device_name)
    ]
    return {
        "keyword": keyword,
        "device_filter": device_name,
        "hours_queried": hours,
        "matches_found": len(matches),
        "logs": matches,
    }


def get_interface_errors(device_name: str, interface: str = None) -> dict:
    """Get interface error and state-change log entries for a device."""
    error_keywords = {"error", "down", "flap", "crc", "drop", "input error", "output drop"}
    errors = [
        l for l in _load_logs()
        if l["device_name"] == device_name
        and any(kw in l["message"].lower() for kw in error_keywords)
        and (interface is None or interface in l["message"])
    ]
    return {
        "device": device_name,
        "interface_filter": interface,
        "error_log_count": len(errors),
        "error_logs": errors,
    }


def get_bgp_log_events(router_name: str, hours: int = 1) -> dict:
    """Get BGP-related log events for a router."""
    bgp_logs = [
        l for l in _load_logs()
        if l["device_name"] == router_name and "bgp" in l["message"].lower()
    ]
    return {
        "router": router_name,
        "hours_queried": hours,
        "bgp_event_count": len(bgp_logs),
        "bgp_events": bgp_logs,
    }
