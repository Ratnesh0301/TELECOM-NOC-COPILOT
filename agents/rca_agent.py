from agents.base_agent import BaseAgent, Tool
from llm.prompt_templates import RCA_SYSTEM_PROMPT
from tools.network_tools import (
    get_bgp_summary,
    get_cpu_memory_utilization,
    get_interface_status,
    get_link_utilization,
    get_routing_table,
    ping_device,
)
from tools.ticket_tools import search_similar_incidents


class RCAAgent(BaseAgent):
    """Phase 4 — Confirms the root cause with device-level evidence and historical precedent."""

    @property
    def name(self) -> str:
        return "Root Cause Analysis Agent"

    @property
    def system_prompt(self) -> str:
        return RCA_SYSTEM_PROMPT

    def __init__(self, llm_client, console=None):
        super().__init__(llm_client, console)
        self._register_tools()

    def _register_tools(self):
        self.register_tool(Tool(
            name="ping_device",
            description="Ping a host/IP to verify reachability.",
            parameters={
                "type": "object",
                "properties": {
                    "host": {"type": "string", "description": "IP address or hostname"},
                    "count": {"type": "integer", "default": 4},
                },
                "required": ["host"],
            },
            function=ping_device,
        ))
        self.register_tool(Tool(
            name="get_interface_status",
            description="Get interface status (UP/DOWN, errors, utilization) from a network device.",
            parameters={
                "type": "object",
                "properties": {
                    "device_name": {"type": "string"},
                    "interface": {"type": "string", "description": "Optional: specific interface name"},
                },
                "required": ["device_name"],
            },
            function=get_interface_status,
        ))
        self.register_tool(Tool(
            name="get_bgp_summary",
            description="Get BGP neighbor summary for a router — states, prefix counts, uptime.",
            parameters={
                "type": "object",
                "properties": {
                    "router_name": {"type": "string"},
                },
                "required": ["router_name"],
            },
            function=get_bgp_summary,
        ))
        self.register_tool(Tool(
            name="get_cpu_memory_utilization",
            description="Get current CPU and memory utilization for a device.",
            parameters={
                "type": "object",
                "properties": {
                    "device_name": {"type": "string"},
                },
                "required": ["device_name"],
            },
            function=get_cpu_memory_utilization,
        ))
        self.register_tool(Tool(
            name="get_link_utilization",
            description="Get bandwidth utilization percentage for a specific interface.",
            parameters={
                "type": "object",
                "properties": {
                    "device_name": {"type": "string"},
                    "interface": {"type": "string"},
                },
                "required": ["device_name", "interface"],
            },
            function=get_link_utilization,
        ))
        self.register_tool(Tool(
            name="get_routing_table",
            description="Get routing table summary or look up a specific prefix on a router.",
            parameters={
                "type": "object",
                "properties": {
                    "device_name": {"type": "string"},
                    "prefix": {"type": "string", "description": "Optional: specific prefix to look up"},
                },
                "required": ["device_name"],
            },
            function=get_routing_table,
        ))
        self.register_tool(Tool(
            name="search_similar_incidents",
            description="Search historical incident database for similar past issues and their resolutions.",
            parameters={
                "type": "object",
                "properties": {
                    "issue_type": {
                        "type": "string",
                        "description": "e.g. BGP_SESSION_DOWN, HIGH_CPU, LINK_DOWN, HIGH_UTILIZATION",
                    },
                    "device_type": {"type": "string", "description": "Optional: router/switch/firewall/server"},
                },
                "required": ["issue_type"],
            },
            function=search_similar_incidents,
        ))
