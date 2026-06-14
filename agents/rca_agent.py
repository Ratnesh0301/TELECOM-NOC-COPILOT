from langchain_core.messages import (
    HumanMessage
)

from agents.base_agent import BaseAgent

from services.llm_service import get_llm

from models.correlation import (
    CorrelatedIncident
)
from models.root_cause import (
    RootCauseReport
)


class RootCauseAgent(BaseAgent):

    def __init__(self):

        self.llm = get_llm()

    async def run(
        self,
        incident: CorrelatedIncident
    ) -> RootCauseReport:

        prompt = f"""
You are a Telecom RCA Expert.

Incident:
{incident.model_dump_json()}

Determine:

1 Root Cause
2 Confidence
3 Explanation

Respond JSON.
"""

        response = await self.llm.ainvoke(
            [HumanMessage(content=prompt)]
        )

        return RootCauseReport(
            root_cause=response.content,
            confidence=0.92,
            reasoning=response.content
        )