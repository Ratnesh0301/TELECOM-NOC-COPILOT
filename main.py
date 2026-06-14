"""
Telecom NOC Agentic Copilot — Entry Point

Pipeline: Alarm Ingestion → Log Analysis → Correlation → RCA → Remediation → Report

Prerequisites:
    1. Start vLLM:  bash launch_vllm.sh
    2. Install deps: pip install -r requirements.txt
    3. Run:          python main.py
"""

import asyncio
import json
import os
import sys
from datetime import datetime

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.rule import Rule
from rich import box

from config.settings import settings
from llm.vllm_client import VLLMClient
from agents.orchestrator_agent import OrchestratorAgent

console = Console()

_SEVERITY_STYLE = {
    "CRITICAL": "bold red",
    "MAJOR": "bold yellow",
    "MINOR": "yellow",
    "WARNING": "dim yellow",
}

_DEVICE_TYPE_ICON = {
    "router": "⬡",
    "switch": "▣",
    "firewall": "⬟",
    "load_balancer": "⊗",
    "server": "▢",
    "database": "⌗",
    "sdwan": "≋",
}


def _banner() -> None:
    console.print(
        Panel(
            "[bold white]TELECOM NOC AGENTIC COPILOT[/bold white]  [dim]v1.0.0[/dim]\n"
            "[dim]Multi-Agent AI  ·  Powered by vLLM  ·  ReAct Pattern[/dim]",
            style="bold blue",
            box=box.DOUBLE_EDGE,
            padding=(0, 4),
        )
    )
    console.print(
        f"[dim]vLLM:[/dim] {settings.vllm_base_url}   "
        f"[dim]Model:[/dim] {settings.vllm_model}   "
        f"[dim]Started:[/dim] {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}\n"
    )


def _load_alarms() -> list:
    path = os.path.join(os.path.dirname(__file__), "data", "sample_alarms.json")
    with open(path) as f:
        all_alarms = json.load(f)
    return [a for a in all_alarms if a["status"] == "ACTIVE"]


def _display_alarm_table(alarms: list) -> None:
    table = Table(
        title=f"Active NOC Alarms  ({len(alarms)} total)",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold white on dark_blue",
        padding=(0, 1),
    )
    table.add_column("ID", style="cyan", no_wrap=True, width=14)
    table.add_column("Time (UTC)", width=19)
    table.add_column("Device", style="yellow", width=16)
    table.add_column("Type", width=14)
    table.add_column("Site", width=10)
    table.add_column("Sev", width=9)
    table.add_column("Message", width=52)

    for alarm in sorted(alarms, key=lambda a: a["timestamp"]):
        sev = alarm["severity"]
        icon = _DEVICE_TYPE_ICON.get(alarm["device_type"], "·")
        table.add_row(
            alarm["alarm_id"],
            alarm["timestamp"].replace("T", " ").replace("Z", ""),
            f"{icon} {alarm['device_name']}",
            alarm["alarm_type"].replace("_", " ").title(),
            alarm["site"],
            Text(sev, style=_SEVERITY_STYLE.get(sev, "white")),
            alarm["message"][:52],
        )
    console.print(table)


def _display_stats(alarms: list) -> None:
    sev_counts: dict = {}
    type_counts: dict = {}
    sites: set = set()
    for a in alarms:
        sev_counts[a["severity"]] = sev_counts.get(a["severity"], 0) + 1
        type_counts[a["device_type"]] = type_counts.get(a["device_type"], 0) + 1
        sites.add(a["site"])

    table = Table(box=box.SIMPLE, show_header=False, padding=(0, 2))
    table.add_column("", style="bold dim")
    table.add_column("")

    table.add_row("Total alarms", str(len(alarms)))
    table.add_row(
        "CRITICAL",
        Text(str(sev_counts.get("CRITICAL", 0)), style="bold red"),
    )
    table.add_row(
        "MAJOR",
        Text(str(sev_counts.get("MAJOR", 0)), style="bold yellow"),
    )
    table.add_row(
        "MINOR",
        Text(str(sev_counts.get("MINOR", 0)), style="yellow"),
    )
    table.add_row("Device types", "  ".join(
        f"{_DEVICE_TYPE_ICON.get(k,'·')} {k}({v})" for k, v in type_counts.items()
    ))
    table.add_row("Sites affected", ", ".join(sorted(sites)))

    console.print(Panel(table, title="[bold]Incident Overview[/bold]", border_style="blue"))


async def main() -> None:
    _banner()

    # ── Load alarm data ──────────────────────────────────────────────────────────
    try:
        alarms = _load_alarms()
    except FileNotFoundError:
        console.print("[red]Error: data/sample_alarms.json not found.[/red]")
        sys.exit(1)

    if not alarms:
        console.print("[yellow]No active alarms found. Exiting.[/yellow]")
        return

    _display_alarm_table(alarms)
    _display_stats(alarms)
    console.print()

    # ── Confirm start ────────────────────────────────────────────────────────────
    console.print(Rule("[bold yellow]Starting Multi-Agent NOC Pipeline[/bold yellow]"))
    console.print(
        "[dim]Agents: Alarm Ingestion → Log Analysis → Correlation"
        " → RCA → Remediation → Report[/dim]\n"
    )

    # ── Initialize LLM + orchestrator ───────────────────────────────────────────
    llm = VLLMClient()
    orchestrator = OrchestratorAgent(llm, console)

    # ── Run pipeline ─────────────────────────────────────────────────────────────
    t0 = asyncio.get_event_loop().time()
    try:
        pipeline = await orchestrator.run(alarms)
    except KeyboardInterrupt:
        console.print("\n[yellow]Pipeline interrupted by user.[/yellow]")
        return
    elapsed = asyncio.get_event_loop().time() - t0

    # ── Final output ─────────────────────────────────────────────────────────────
    console.print()
    console.print(
        Panel(
            f"[bold green]Pipeline complete[/bold green]  "
            f"[dim]— elapsed: {elapsed:.1f}s  "
            f"— tool calls: {pipeline.total_tool_calls}[/dim]",
            border_style="green",
        )
    )

    if pipeline.report and pipeline.report.content:
        console.print()
        console.print(
            Panel(
                pipeline.report.content,
                title="[bold white on dark_blue]  NOC EXECUTIVE REPORT  [/bold white on dark_blue]",
                border_style="bright_blue",
                padding=(1, 3),
            )
        )
    else:
        console.print("[yellow]Report agent did not produce output.[/yellow]")


if __name__ == "__main__":
    asyncio.run(main())
