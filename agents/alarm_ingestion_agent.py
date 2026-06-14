from agents.base_agent import BaseAgent, Tool
from llm.prompt_templates import ALARM_INGESTION_SYSTEM_PROMPT
from tools.alarm_tools import (
    get_active_alarms,
    get_alarm_count_by_severity,
    get_alarm_details,
    get_alarm_history,
)


class AlarmIngestionAgent(BaseAgent):
    """Phase 1 — Ingests, normalizes, and triages alarms from all device types."""

    @property
    def name(self) -> str:
        return "Alarm Ingestion Agent"

    @property
    def system_prompt(self) -> str:
        return ALARM_INGESTION_SYSTEM_PROMPT

    def __init__(self, llm_client, console=None):
        super().__init__(llm_client, console)
        self._register_tools()

    def _register_tools(self):
        self.register_tool(Tool(
            name="get_active_alarms",
            description=(
                "Fetch all active alarms from the NMS. "
                "Optional filters: device_type (router/switch/firewall/server/database/load_balancer/sdwan), "
                "severity (CRITICAL/MAJOR/MINOR/WARNING), site (e.g. NYC-DC1)."
            ),
            parameters={
                "type": "object",
                "properties": {
                    "device_type": {"type": "string"},
                    "severity": {"type": "string"},
                    "site": {"type": "string"},
                },
            },
            function=get_active_alarms,
        ))
        self.register_tool(Tool(
            name="get_alarm_count_by_severity",
            description="Count active alarms grouped by severity level (quick overview).",
            parameters={"type": "object", "properties": {}},
            function=get_alarm_count_by_severity,
        ))
        self.register_tool(Tool(
            name="get_alarm_details",
            description="Retrieve full detail of one alarm by its alarm_id.",
            parameters={
                "type": "object",
                "properties": {
                    "alarm_id": {"type": "string", "description": "e.g. ALM-2026-001"},
                },
                "required": ["alarm_id"],
            },
            function=get_alarm_details,
        ))
        self.register_tool(Tool(
            name="get_alarm_history",
            description="Get alarm history for a specific device over the last N hours.",
            parameters={
                "type": "object",
                "properties": {
                    "device_name": {"type": "string"},
                    "hours": {"type": "integer", "default": 24},
                },
                "required": ["device_name"],
            },
            function=get_alarm_history,
        ))
