from langchain_core.messages import HumanMessage

from agents.base_agent import BaseAgent

from models.log_analysis import LogAnalysisResult

from services.llm_service import get_llm
from services.parser_service import LogParser


class LogAnalysisAgent(BaseAgent):

    def __init__(self):

        self.llm = get_llm()

    async def run(
        self,
        logs: list[str]
    ) -> LogAnalysisResult:

        prompt = f"""
Analyze the following logs.

Logs:
{chr(10).join(logs)}

Return JSON:
{{
 "detected_patterns":[],
 "anomalies":[],
 "summary":""
}}
"""

        response = await self.llm.ainvoke(
            [HumanMessage(content=prompt)]
        )

        errors = LogParser.count_errors(logs)

        warnings = LogParser.count_warnings(logs)

        return LogAnalysisResult(
            total_errors=errors,
            total_warnings=warnings,
            detected_patterns=[],
            anomalies=[],
            summary=response.content
        )