from agents.base_agent import BaseAgent, Tool
from llm.prompt_templates import REMEDIATION_SYSTEM_PROMPT
from tools.correlation_tools import get_affected_services
from tools.ticket_tools import (
    create_incident_ticket,
    escalate_ticket,
    get_runbook,
    search_similar_incidents,
    update_ticket,
)


class RemediationAgent(BaseAgent):
    """Phase 5 — Produces runbook-driven remediation steps, creates tickets, and escalates."""

    @property
    def name(self) -> str:
        return "Remediation Agent"

    @property
    def system_prompt(self) -> str:
        return REMEDIATION_SYSTEM_PROMPT

    def __init__(self, llm_client, console=None):
        super().__init__(llm_client, console)
        self._register_tools()

    def _register_tools(self):
        self.register_tool(Tool(
            name="get_runbook",
            description="Fetch the NOC remediation runbook for a specific issue type.",
            parameters={
                "type": "object",
                "properties": {
                    "issue_type": {
                        "type": "string",
                        "description": "e.g. BGP_SESSION_DOWN, HIGH_CPU, LINK_DOWN",
                    },
                    "device_type": {"type": "string", "description": "Optional device type filter"},
                },
                "required": ["issue_type"],
            },
            function=get_runbook,
        ))
        self.register_tool(Tool(
            name="search_similar_incidents",
            description="Search historical incidents for proven resolutions to similar issues.",
            parameters={
                "type": "object",
                "properties": {
                    "issue_type": {"type": "string"},
                    "device_type": {"type": "string"},
                },
                "required": ["issue_type"],
            },
            function=search_similar_incidents,
        ))
        self.register_tool(Tool(
            name="get_affected_services",
            description="Get services and customers impacted — used to populate the incident ticket.",
            parameters={
                "type": "object",
                "properties": {
                    "device_name": {"type": "string"},
                },
                "required": ["device_name"],
            },
            function=get_affected_services,
        ))
        self.register_tool(Tool(
            name="create_incident_ticket",
            description="Create a P1/P2/P3/P4 incident ticket in ITSM.",
            parameters={
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "severity": {"type": "string", "enum": ["P1", "P2", "P3", "P4"]},
                    "description": {"type": "string"},
                    "affected_cis": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of affected Configuration Items (device names)",
                    },
                    "assignment_group": {"type": "string", "default": "NOC-L2"},
                },
                "required": ["title", "severity", "description", "affected_cis"],
            },
            function=create_incident_ticket,
        ))
        self.register_tool(Tool(
            name="escalate_ticket",
            description="Escalate an incident ticket to a specialist team.",
            parameters={
                "type": "object",
                "properties": {
                    "ticket_id": {"type": "string"},
                    "escalation_team": {
                        "type": "string",
                        "description": "e.g. Network-Engineering, ISP-NOC, Security-Team, DBA-Team",
                    },
                    "reason": {"type": "string"},
                },
                "required": ["ticket_id", "escalation_team", "reason"],
            },
            function=escalate_ticket,
        ))
        self.register_tool(Tool(
            name="update_ticket",
            description="Add a work note or change status of an existing incident ticket.",
            parameters={
                "type": "object",
                "properties": {
                    "ticket_id": {"type": "string"},
                    "update_text": {"type": "string"},
                    "status": {
                        "type": "string",
                        "enum": ["OPEN", "IN_PROGRESS", "PENDING_VENDOR", "RESOLVED"],
                    },
                },
                "required": ["ticket_id", "update_text"],
            },
            function=update_ticket,
        ))
