import json
import os
import uuid
from datetime import datetime
from config.settings import settings

_tickets_db: dict = {}


def create_incident_ticket(
    title: str,
    severity: str,
    description: str,
    affected_cis: list,
    assignment_group: str = "NOC-L2",
) -> dict:
    """Create a new incident ticket in the ITSM system."""
    ticket_id = f"INC{str(uuid.uuid4())[:8].upper()}"
    ticket = {
        "ticket_id": ticket_id,
        "title": title,
        "severity": severity,
        "description": description,
        "affected_cis": affected_cis,
        "assignment_group": assignment_group,
        "status": "OPEN",
        "created_at": datetime.utcnow().isoformat() + "Z",
        "created_by": "NOC-Copilot",
    }
    _tickets_db[ticket_id] = ticket
    return {"success": True, "ticket_id": ticket_id, "ticket": ticket}


def update_ticket(ticket_id: str, update_text: str, status: str = None) -> dict:
    """Add a work note to an existing incident ticket."""
    if ticket_id not in _tickets_db:
        return {"success": False, "error": f"Ticket {ticket_id} not found"}
    ticket = _tickets_db[ticket_id]
    ticket["last_update"] = update_text
    ticket["updated_at"] = datetime.utcnow().isoformat() + "Z"
    if status:
        ticket["status"] = status
    return {"success": True, "ticket_id": ticket_id, "status": ticket["status"]}


def escalate_ticket(ticket_id: str, escalation_team: str, reason: str) -> dict:
    """Escalate an incident ticket to a specialist team."""
    return {
        "success": True,
        "ticket_id": ticket_id,
        "escalated_to": escalation_team,
        "escalation_reason": reason,
        "escalated_at": datetime.utcnow().isoformat() + "Z",
        "escalated_by": "NOC-Copilot",
    }


def search_similar_incidents(issue_type: str, device_type: str = None) -> dict:
    """Search historical incident database for similar past issues."""
    history: dict = {
        "BGP_SESSION_DOWN": [
            {
                "ticket_id": "INC20250315A",
                "title": "BGP session down to ISP-A — NYC-DC1",
                "root_cause": "ISP-A fiber break at carrier POP",
                "resolution": "ISP repaired fiber; BGP re-established. Traffic restored in 47 minutes.",
                "ttd_minutes": 47,
                "date": "2025-03-15",
            },
            {
                "ticket_id": "INC20240822B",
                "title": "BGP peering loss — NYC-DC1 Core Router",
                "root_cause": "BGP hold-timer misconfiguration on ISP side after maintenance",
                "resolution": "ISP NOC corrected timer values; session re-established.",
                "ttd_minutes": 23,
                "date": "2024-08-22",
            },
        ],
        "HIGH_CPU": [
            {
                "ticket_id": "INC20250601A",
                "title": "Core router CPU 98% — NYC-DC1",
                "root_cause": "BGP route flap storm from Tier-1 peer causing excessive route processing",
                "resolution": "Applied BGP route dampening; CPU normalized to 35% within 18 minutes.",
                "ttd_minutes": 18,
                "date": "2025-06-01",
            },
        ],
        "HIGH_UTILIZATION": [
            {
                "ticket_id": "INC20250303B",
                "title": "Backup link saturation during ISP-A outage",
                "root_cause": "Single ISP-A failure caused full traffic load on 10G backup link",
                "resolution": "ISP-A restored. Recommendation: upgrade backup link to 40G.",
                "ttd_minutes": 55,
                "date": "2025-03-03",
            },
        ],
        "LINK_DOWN": [
            {
                "ticket_id": "INC20251120A",
                "title": "Core link down NYC-DC1",
                "root_cause": "SFP transceiver failure — Rx power below threshold",
                "resolution": "SFP replaced; link restored after 85 minutes.",
                "ttd_minutes": 85,
                "date": "2025-11-20",
            },
        ],
    }
    incidents = history.get(issue_type, [])
    return {
        "issue_type": issue_type,
        "device_type_filter": device_type,
        "similar_incidents_found": len(incidents),
        "incidents": incidents,
    }


def get_runbook(issue_type: str, device_type: str = None) -> dict:
    """Fetch the remediation runbook for an issue type."""
    with open(os.path.join(settings.data_dir, "runbooks.json")) as f:
        runbooks = json.load(f)
    for rb in runbooks:
        if issue_type in rb.get("issue_types", []):
            if device_type is None or device_type.lower() in [d.lower() for d in rb.get("device_types", [])]:
                return {"found": True, "runbook": rb}
    return {
        "found": False,
        "issue_type": issue_type,
        "fallback": "No specific runbook found — follow General Escalation SOP NOC-GEN-001",
    }
