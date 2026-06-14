from agents.base_agent import BaseAgent, Tool
from llm.prompt_templates import LOG_ANALYSIS_SYSTEM_PROMPT
from tools.log_tools import (
    get_bgp_log_events,
    get_device_logs,
    get_interface_errors,
    search_logs,
)


class LogAnalysisAgent(BaseAgent):
    """Phase 2 — Pulls device logs and extracts the event sequence leading to the incident."""

    @property
    def name(self) -> str:
        return "Log Analysis Agent"

    @property
    def system_prompt(self) -> str:
        return LOG_ANALYSIS_SYSTEM_PROMPT

    def __init__(self, llm_client, console=None):
        super().__init__(llm_client, console)
        self._register_tools()

    def _register_tools(self):
        self.register_tool(Tool(
            name="get_device_logs",
            description="Fetch recent syslog/event logs from a specific device.",
            parameters={
                "type": "object",
                "properties": {
                    "device_name": {"type": "string"},
                    "log_type": {
                        "type": "string",
                        "enum": ["syslog", "event", "error", "all"],
                        "default": "syslog",
                    },
                    "minutes": {"type": "integer", "default": 30},
                },
                "required": ["device_name"],
            },
            function=get_device_logs,
        ))
        self.register_tool(Tool(
            name="search_logs",
            description="Search logs across all devices (or one device) for a keyword.",
            parameters={
                "type": "object",
                "properties": {
                    "keyword": {"type": "string"},
                    "device_name": {"type": "string", "description": "Optional: restrict to one device"},
                    "hours": {"type": "integer", "default": 1},
                },
                "required": ["keyword"],
            },
            function=search_logs,
        ))
        self.register_tool(Tool(
            name="get_interface_errors",
            description="Get interface error and state-change log entries for a device.",
            parameters={
                "type": "object",
                "properties": {
                    "device_name": {"type": "string"},
                    "interface": {"type": "string", "description": "Optional: restrict to one interface"},
                },
                "required": ["device_name"],
            },
            function=get_interface_errors,
        ))
        self.register_tool(Tool(
            name="get_bgp_log_events",
            description="Get BGP-related log events for a router (session changes, notifications).",
            parameters={
                "type": "object",
                "properties": {
                    "router_name": {"type": "string"},
                    "hours": {"type": "integer", "default": 1},
                },
                "required": ["router_name"],
            },
            function=get_bgp_log_events,
        ))
