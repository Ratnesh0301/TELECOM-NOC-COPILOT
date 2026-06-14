from agents.base_agent import BaseAgent, Tool
from llm.prompt_templates import CORRELATION_SYSTEM_PROMPT
from tools.correlation_tools import (
    correlate_by_timewindow,
    find_common_upstream,
    get_affected_services,
    get_downstream_impact,
    get_network_topology,
)


class CorrelationAgent(BaseAgent):
    """Phase 3 — Correlates alarms/logs across devices to identify the causal chain."""

    @property
    def name(self) -> str:
        return "Correlation Agent"

    @property
    def system_prompt(self) -> str:
        return CORRELATION_SYSTEM_PROMPT

    def __init__(self, llm_client, console=None):
        super().__init__(llm_client, console)
        self._register_tools()

    def _register_tools(self):
        self.register_tool(Tool(
            name="correlate_by_timewindow",
            description="Check if a list of alarms occurred within a time window (temporal correlation).",
            parameters={
                "type": "object",
                "properties": {
                    "alarm_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of alarm IDs to correlate",
                    },
                    "window_minutes": {"type": "integer", "default": 5},
                },
                "required": ["alarm_ids"],
            },
            function=correlate_by_timewindow,
        ))
        self.register_tool(Tool(
            name="get_network_topology",
            description="Get the network topology graph, optionally centered on one device.",
            parameters={
                "type": "object",
                "properties": {
                    "device_name": {"type": "string", "description": "Optional: center around this device"},
                },
            },
            function=get_network_topology,
        ))
        self.register_tool(Tool(
            name="find_common_upstream",
            description="Find common upstream devices shared by a list of affected devices.",
            parameters={
                "type": "object",
                "properties": {
                    "device_names": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["device_names"],
            },
            function=find_common_upstream,
        ))
        self.register_tool(Tool(
            name="get_downstream_impact",
            description="Get the full downstream cascade tree caused by a specific device failure.",
            parameters={
                "type": "object",
                "properties": {
                    "device_name": {"type": "string"},
                },
                "required": ["device_name"],
            },
            function=get_downstream_impact,
        ))
        self.register_tool(Tool(
            name="get_affected_services",
            description="Get services and downstream devices impacted by a device failure.",
            parameters={
                "type": "object",
                "properties": {
                    "device_name": {"type": "string"},
                },
                "required": ["device_name"],
            },
            function=get_affected_services,
        ))
