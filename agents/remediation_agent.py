from langchain_core.messages import (
    HumanMessage
)

from agents.base_agent import BaseAgent

from services.llm_service import get_llm

from models.root_cause import (
    RootCauseReport
)
from models.remediation import (
    RemediationPlan
)

from tools.cli_tools import (
    CLITool
)


class RemediationAgent(BaseAgent):

    def __init__(self):

        self.llm = get_llm()

        self.cli_tool = CLITool()

    async def run(
        self,
        rca: RootCauseReport
    ) -> RemediationPlan:

        commands = (
            self.cli_tool.get_commands(
                "BGP"
            )
        )

        prompt = f"""
Root Cause:
{rca.root_cause}

Generate remediation plan.
"""

        response = await self.llm.ainvoke(
            [HumanMessage(content=prompt)]
        )

        return RemediationPlan(
            actions=[
                response.content
            ],
            cli_commands=commands,
            validation_checks=[
                "Verify alarms cleared",
                "Verify routing stable"
            ],
            rollback_steps=[
                "Restore previous config"
            ]
        )