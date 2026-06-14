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

from models.summary import (
    IncidentSummary
)


class SummaryAgent(BaseAgent):

    def __init__(self):

        self.llm = get_llm()

    async def run(
        self,
        rca: RootCauseReport,
        remediation: RemediationPlan
    ) -> IncidentSummary:

        prompt = f"""
Create:

1 Incident Summary
2 Impact Analysis
3 Executive Report

Root Cause:
{rca.root_cause}

Actions:
{remediation.actions}
"""

        response = await self.llm.ainvoke(
            [HumanMessage(content=prompt)]
        )

        return IncidentSummary(
            incident_summary=response.content,
            impact_analysis=response.content,
            executive_report=response.content
        )