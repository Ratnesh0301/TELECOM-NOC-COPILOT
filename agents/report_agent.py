from agents.base_agent import BaseAgent
from llm.prompt_templates import REPORT_SYSTEM_PROMPT


class ReportAgent(BaseAgent):
    """Phase 6 — Synthesizes all agent findings into the NOC executive report.

    No tools needed: this agent works purely from context provided by the orchestrator.
    """

    @property
    def name(self) -> str:
        return "Report Agent"

    @property
    def system_prompt(self) -> str:
        return REPORT_SYSTEM_PROMPT

    def __init__(self, llm_client, console=None):
        super().__init__(llm_client, console)
        # No tools registered intentionally — report is synthesized from context
