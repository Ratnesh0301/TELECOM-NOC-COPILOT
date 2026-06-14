import uuid

from langchain_core.messages import (
    HumanMessage
)

from agents.base_agent import BaseAgent

from services.llm_service import get_llm

from models.alarm import AlarmRecord
from models.log_analysis import (
    LogAnalysisResult
)
from models.correlation import (
    CorrelatedIncident
)


class CorrelationAgent(BaseAgent):

    def __init__(self):

        self.llm = get_llm()

    async def run(
        self,
        alarm: AlarmRecord,
        analysis: LogAnalysisResult
    ) -> CorrelatedIncident:

        prompt = f"""
You are a Telecom Correlation Agent.

Alarm:
{alarm.model_dump_json()}

Analysis:
{analysis.model_dump_json()}

Determine:
1. Related events
2. Cascading failures
3. Correlation summary

Return concise report.
"""

        response = await self.llm.ainvoke(
            [HumanMessage(content=prompt)]
        )

        return CorrelatedIncident(
            incident_group_id=str(
                uuid.uuid4()
            ),
            affected_devices=[
                alarm.device_name
            ],
            related_events=[
                alarm.event_type
            ],
            cascading_failure=True,
            correlation_summary=response.content
        )