from dataclasses import dataclass, field
from typing import Optional

from rich.console import Console
from rich import box
from rich.panel import Panel
from rich.table import Table

from agents.base_agent import AgentResult
from agents.alarm_ingestion_agent import AlarmIngestionAgent
from agents.log_analysis_agent import LogAnalysisAgent
from agents.correlation_agent import CorrelationAgent
from agents.rca_agent import RCAAgent
from agents.remediation_agent import RemediationAgent
from agents.report_agent import ReportAgent


@dataclass
class PipelineResult:
    alarm_analysis: Optional[AgentResult] = None
    log_analysis: Optional[AgentResult] = None
    correlation: Optional[AgentResult] = None
    rca: Optional[AgentResult] = None
    remediation: Optional[AgentResult] = None
    report: Optional[AgentResult] = None
    total_tool_calls: int = 0
    success: bool = True


class OrchestratorAgent:
    """Supervisor that runs all six NOC agents in sequence, threading context between stages.

    Pipeline:
      Alarm Ingestion → Log Analysis → Correlation → RCA → Remediation → Report
    """

    PIPELINE_STAGES = [
        "Alarm Ingestion",
        "Log Analysis",
        "Correlation",
        "Root Cause Analysis",
        "Remediation",
        "Executive Report",
    ]

    def __init__(self, llm_client, console: Console = None):
        self.llm = llm_client
        self.console = console or Console()

        self._alarm_agent = AlarmIngestionAgent(llm_client, console)
        self._log_agent = LogAnalysisAgent(llm_client, console)
        self._corr_agent = CorrelationAgent(llm_client, console)
        self._rca_agent = RCAAgent(llm_client, console)
        self._rem_agent = RemediationAgent(llm_client, console)
        self._report_agent = ReportAgent(llm_client, console)

    async def run(self, alarms: list) -> PipelineResult:
        result = PipelineResult()

        self._print_header(alarms)

        # ── Phase 1: Alarm Ingestion ────────────────────────────────────────────
        result.alarm_analysis = await self._alarm_agent.run(
            self._alarm_task(alarms)
        )

        # ── Phase 2: Log Analysis ───────────────────────────────────────────────
        devices = list(dict.fromkeys(a["device_name"] for a in alarms))  # preserve order, dedup
        result.log_analysis = await self._log_agent.run(
            self._log_task(devices, result.alarm_analysis.content)
        )

        # ── Phase 3: Correlation ────────────────────────────────────────────────
        alarm_ids = [a["alarm_id"] for a in alarms]
        result.correlation = await self._corr_agent.run(
            self._correlation_task(alarm_ids, result.alarm_analysis.content, result.log_analysis.content)
        )

        # ── Phase 4: Root Cause Analysis ────────────────────────────────────────
        result.rca = await self._rca_agent.run(
            self._rca_task(result.correlation.content, alarms)
        )

        # ── Phase 5: Remediation ────────────────────────────────────────────────
        result.remediation = await self._rem_agent.run(
            self._remediation_task(result.rca.content)
        )

        # ── Phase 6: Executive Report ────────────────────────────────────────────
        result.report = await self._report_agent.run(
            self._report_task(result, alarms)
        )

        result.total_tool_calls = sum(
            len(r.tool_calls_made)
            for r in (
                result.alarm_analysis, result.log_analysis, result.correlation,
                result.rca, result.remediation, result.report,
            )
            if r
        )
        self._print_pipeline_summary(result)
        return result

    # ── Task builders ────────────────────────────────────────────────────────────

    def _alarm_task(self, alarms: list) -> str:
        lines = "\n".join(
            f"  [{a['severity']}] {a['alarm_id']} | {a['device_name']} ({a['device_type']}) "
            f"@ {a['site']} | {a['timestamp']} | {a['message']}"
            for a in alarms
        )
        return (
            f"Analyze these {len(alarms)} active NOC alarms. "
            f"Fetch full alarm data using your tools, identify the earliest alarm, "
            f"check for an alarm flood pattern, and produce a structured triage report.\n\n"
            f"INCOMING ALARMS:\n{lines}"
        )

    def _log_task(self, devices: list, alarm_ctx: str) -> str:
        return (
            f"Analyze device logs for the following affected devices: {', '.join(devices)}.\n\n"
            f"ALARM TRIAGE CONTEXT:\n{alarm_ctx[:1200]}\n\n"
            f"Retrieve logs from the key devices, focus on the 30 minutes around alarm time. "
            f"Identify: BGP state transitions, interface flaps, error spikes. "
            f"Determine the FIRST error event in the sequence."
        )

    def _correlation_task(self, alarm_ids: list, alarm_ctx: str, log_ctx: str) -> str:
        return (
            f"Correlate these alarm IDs to build the causal chain: {alarm_ids}\n\n"
            f"ALARM TRIAGE:\n{alarm_ctx[:800]}\n\n"
            f"LOG FINDINGS:\n{log_ctx[:800]}\n\n"
            f"Steps: (1) run temporal correlation, (2) fetch topology, "
            f"(3) find common upstream device, (4) get downstream impact tree. "
            f"Conclude with: ROOT CAUSE CANDIDATE, CAUSAL CHAIN, and CONFIDENCE level."
        )

    def _rca_task(self, correlation_ctx: str, alarms: list) -> str:
        primary = alarms[0]["device_name"] if alarms else "unknown"
        return (
            f"Confirm the root cause identified by correlation. Start with {primary}.\n\n"
            f"CORRELATION FINDINGS:\n{correlation_ctx[:1200]}\n\n"
            f"Check: BGP state, interface status, CPU/memory, routing table, link utilization. "
            f"Search historical incidents for similar patterns. "
            f"Conclude with: ROOT CAUSE, CONFIDENCE (CONFIRMED/PROBABLE/POSSIBLE), EVIDENCE list, BLAST RADIUS."
        )

    def _remediation_task(self, rca_ctx: str) -> str:
        return (
            f"Generate a remediation plan based on the confirmed root cause.\n\n"
            f"RCA FINDINGS:\n{rca_ctx[:1200]}\n\n"
            f"Steps: (1) fetch runbook, (2) check historical resolutions, "
            f"(3) get affected services scope, (4) create a P1 incident ticket, "
            f"(5) escalate if ISP or hardware vendor is required. "
            f"Structure output as: IMMEDIATE / SHORT-TERM / LONG-TERM actions + TICKET ID."
        )

    def _report_task(self, pipeline: PipelineResult, alarms: list) -> str:
        return (
            f"Produce the full NOC Executive Report. Use all findings below.\n\n"
            f"ALARM ANALYSIS:\n{pipeline.alarm_analysis.content[:600]}\n\n"
            f"LOG ANALYSIS:\n{pipeline.log_analysis.content[:500]}\n\n"
            f"CORRELATION:\n{pipeline.correlation.content[:600]}\n\n"
            f"ROOT CAUSE ANALYSIS:\n{pipeline.rca.content[:600]}\n\n"
            f"REMEDIATION:\n{pipeline.remediation.content[:600]}\n\n"
            f"Total alarms processed: {len(alarms)} | "
            f"Device types: {len(set(a['device_type'] for a in alarms))} | "
            f"Sites: {list(set(a['site'] for a in alarms))}\n\n"
            f"Include all mandatory sections: Executive Summary, Incident Timeline, "
            f"Root Cause, Impact Assessment, Remediation Actions, Next Steps, Preventive Recommendations."
        )

    # ── Display helpers ─────────────────────────────────────────────────────────

    def _print_header(self, alarms: list) -> None:
        device_types = sorted(set(a["device_type"] for a in alarms))
        sites = sorted(set(a["site"] for a in alarms))
        self.console.print(
            Panel(
                f"[bold white]NOC AGENTIC COPILOT — Multi-Agent Pipeline[/bold white]\n\n"
                f"[cyan]Alarms:[/cyan]       {len(alarms)} active\n"
                f"[cyan]Device types:[/cyan] {', '.join(device_types)}\n"
                f"[cyan]Sites:[/cyan]        {', '.join(sites)}\n"
                f"[cyan]Agents:[/cyan]       {len(self.PIPELINE_STAGES)} stages",
                title="[bold blue]Initializing[/bold blue]",
                border_style="blue",
                box=box.DOUBLE_EDGE,
            )
        )

    def _print_pipeline_summary(self, result: PipelineResult) -> None:
        table = Table(title="Pipeline Summary", box=box.ROUNDED, show_header=True,
                      header_style="bold white on dark_blue")
        table.add_column("Stage", style="cyan")
        table.add_column("Status", width=12)
        table.add_column("Iterations", justify="right")
        table.add_column("Tool Calls", justify="right")

        stages = [
            ("Alarm Ingestion", result.alarm_analysis),
            ("Log Analysis", result.log_analysis),
            ("Correlation", result.correlation),
            ("Root Cause Analysis", result.rca),
            ("Remediation", result.remediation),
            ("Executive Report", result.report),
        ]
        for stage_name, agent_result in stages:
            if agent_result:
                status = "[green]OK[/green]" if agent_result.success else "[red]FAIL[/red]"
                table.add_row(
                    stage_name, status,
                    str(agent_result.iterations),
                    str(len(agent_result.tool_calls_made)),
                )
        table.add_row("[bold]TOTAL[/bold]", "", "", f"[bold]{result.total_tool_calls}[/bold]")
        self.console.print(table)
