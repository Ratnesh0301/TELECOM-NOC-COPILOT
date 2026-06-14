import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Callable, Optional

from rich.console import Console
from rich.panel import Panel


@dataclass
class Tool:
    """Wraps a Python callable with the OpenAI function-calling schema."""

    name: str
    description: str
    parameters: dict  # JSON Schema object
    function: Callable

    def to_openai_schema(self) -> dict:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }


@dataclass
class AgentResult:
    agent_name: str
    content: str
    iterations: int
    tool_calls_made: list = field(default_factory=list)
    success: bool = True
    error: Optional[str] = None


class BaseAgent(ABC):
    """ReAct-loop agent: Reason → Act (tool call) → Observe → repeat until done."""

    def __init__(self, llm_client, console: Console = None):
        self.llm = llm_client
        self.console = console or Console()
        self._tools: dict[str, Tool] = {}
        self.messages: list[dict] = []

    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def system_prompt(self) -> str: ...

    def register_tool(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def _tool_definitions(self) -> list[dict]:
        return [t.to_openai_schema() for t in self._tools.values()]

    async def _call_tool(self, tool_call) -> str:
        """Execute one tool call and return the JSON-stringified result."""
        name = tool_call.function.name
        try:
            args: dict = json.loads(tool_call.function.arguments)
        except (json.JSONDecodeError, ValueError):
            args = {}

        args_repr = ", ".join(f"{k}={repr(v)}" for k, v in args.items())
        self.console.print(f"    [cyan]⚙  {name}[/cyan]([dim]{args_repr}[/dim])")

        if name not in self._tools:
            return json.dumps({"error": f"Unknown tool: {name}"})

        try:
            result = self._tools[name].function(**args)
            snippet = json.dumps(result)
            preview = snippet[:160] + ("…" if len(snippet) > 160 else "")
            self.console.print(f"    [green]↳[/green] [dim]{preview}[/dim]")
            return json.dumps(result)
        except Exception as exc:
            self.console.print(f"    [red]✗ Tool error:[/red] {exc}")
            return json.dumps({"error": str(exc)})

    async def run(self, task: str) -> AgentResult:
        """Run the ReAct loop for the given task and return a structured result."""
        from config.settings import settings

        self.console.rule(f"[bold blue]{self.name}[/bold blue]")
        self.console.print(f"[dim]{task[:200]}[/dim]\n")

        self.messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": task},
        ]
        tool_log: list[dict] = []

        for iteration in range(settings.max_agent_iterations):
            try:
                tools = self._tool_definitions() if self._tools else None
                response = await self.llm.chat_with_tools(
                    messages=self.messages,
                    tools=tools,
                    temperature=settings.temperature,
                    max_tokens=settings.max_tokens,
                )
            except Exception as exc:
                self.console.print(f"[red]LLM error: {exc}[/red]")
                return AgentResult(
                    agent_name=self.name,
                    content=f"LLM error: {exc}",
                    iterations=iteration + 1,
                    success=False,
                    error=str(exc),
                )

            msg = response.choices[0].message

            # Build serialisable dict to append to history
            msg_dict: dict = {"role": "assistant", "content": msg.content or ""}
            if msg.tool_calls:
                msg_dict["tool_calls"] = [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                    }
                    for tc in msg.tool_calls
                ]
            self.messages.append(msg_dict)

            if msg.tool_calls:
                for tc in msg.tool_calls:
                    tool_log.append({"tool": tc.function.name, "args": tc.function.arguments})
                    result = await self._call_tool(tc)
                    self.messages.append(
                        {"role": "tool", "tool_call_id": tc.id, "content": result}
                    )
            else:
                final = msg.content or ""
                self.console.print(
                    Panel(final, title=f"[green]{self.name} — Result[/green]", border_style="green")
                )
                return AgentResult(
                    agent_name=self.name,
                    content=final,
                    iterations=iteration + 1,
                    tool_calls_made=tool_log,
                )

        return AgentResult(
            agent_name=self.name,
            content="Max iterations reached without a final answer.",
            iterations=settings.max_agent_iterations,
            tool_calls_made=tool_log,
            success=False,
        )
