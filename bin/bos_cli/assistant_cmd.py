"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Layer: L0
Summary: B-OS Intelligent Assistant CLI integration
Tags:
  - cli
  - assistant
  - llm
  - phase4
Authority: docs/phase4_99percent_iteration/01_llm_integration.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Assistant Cmd ≡ Module
# 内涵 ≝ {Assistant, Cmd}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, AssistantCmd)}
# 功能 ⊢ {Assistant_Cmd, Init_Assistant, Validate_Cmd}
# =============================================================================


# B-OS Intelligent Assistant CLI Module
#
# Provides natural language interface for B-OS management via CLI.
# Part of Phase 4: 99%+ Maturity Iteration

import argparse
import asyncio
from typing import Protocol, TypedDict

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table

console = Console()


class _PerformanceStats(TypedDict):
    queries_processed: int
    avg_response_time: float


class _AssistantLike(Protocol):
    llm_provider: str
    model_name: str
    _initialized: bool
    _performance_stats: _PerformanceStats

    async def process_query(
        self, query: str, session_id: str | None = None
    ) -> dict[str, object]: ...


def register_assistant_parser(subparsers: argparse._SubParsersAction) -> None:
    """Register the 'assistant' subcommand parser"""

    assistant_parser = subparsers.add_parser(
        "assistant",
        help="AI-powered natural language interface for B-OS",
        description=(
            "Interact with B-OS using natural language.\n\n"
            "The assistant understands commands like:\n"
            "  - 'Check system status'\n"
            "  - 'Show D-Memory health'\n"
            "  - 'Optimize storage configuration'\n"
            "  - 'Troubleshoot recent issues'\n\n"
            "Use --interactive for a conversational session."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            '  bos assistant "Check D-Execution status"\n'
            '  bos assistant "Give me optimization recommendations"\n'
            "  bos assistant --interactive              # conversational mode\n"
            "  bos assistant --status                   # show assistant status"
        ),
    )

    assistant_parser.add_argument(
        "query",
        nargs="?",
        help="Natural language query to the assistant",
    )

    assistant_parser.add_argument(
        "-i",
        "--interactive",
        action="store_true",
        help="Enter interactive conversational mode",
    )

    assistant_parser.add_argument(
        "--status",
        action="store_true",
        help="Show assistant system status",
    )

    assistant_parser.add_argument(
        "--json",
        action="store_true",
        help="Output in JSON format",
    )


async def handle_assistant(args: argparse.Namespace) -> int:
    """Handle the 'assistant' subcommand"""

    # Import here to avoid circular imports and heavy startup
    try:
        from organs.D_Logos.organs.llm_intelligent_assistant import LLMIntelligentAssistant
    except ImportError as e:
        console.print(f"[red]Error: Could not load assistant module: {e}[/red]")
        return 1

    assistant = LLMIntelligentAssistant()

    # Initialize
    with console.status("[bold green]Initializing B-OS Assistant..."):
        success = await assistant.initialize()

    if not success:
        console.print("[red]Failed to initialize assistant[/red]")
        return 1

    # Handle status request
    if args.status:
        return _show_status(assistant, args.json)

    # Handle interactive mode
    if args.interactive:
        return await _run_interactive(assistant)

    # Handle single query
    if args.query:
        return await _run_single_query(assistant, args.query, args.json)

    # No query provided
    console.print("[yellow]Please provide a query or use --interactive mode[/yellow]")
    console.print("\nExamples:")
    console.print('  bos assistant "Check system status"')
    console.print("  bos assistant --interactive")
    return 1


def _show_status(assistant: _AssistantLike, json_output: bool) -> int:
    """Display assistant status"""
    stats = assistant._performance_stats

    if json_output:
        import json

        print(
            json.dumps(
                {
                    "provider": assistant.llm_provider,
                    "model": assistant.model_name,
                    "initialized": assistant._initialized,
                    "queries_processed": stats["queries_processed"],
                    "avg_response_time": stats["avg_response_time"],
                },
                indent=2,
            )
        )
    else:
        table = Table(title="B-OS Assistant Status", show_header=True)
        table.add_column("Property", style="cyan")
        table.add_column("Value", style="green")

        table.add_row("Provider", assistant.llm_provider)
        table.add_row("Model", assistant.model_name)
        table.add_row("Initialized", "✓" if assistant._initialized else "✗")
        table.add_row("Queries Processed", str(stats["queries_processed"]))
        table.add_row("Avg Response Time", f"{stats['avg_response_time']:.3f}s")

        console.print(table)

    return 0


async def _run_single_query(
    assistant: _AssistantLike, query: str, json_output: bool
) -> int:
    """Run a single query and display results"""

    with console.status(f"[bold blue]Processing: {query}..."):
        result = await assistant.process_query(query)

    if not result.get("success"):
        console.print(f"[red]Error: {result.get('error', 'Unknown error')}[/red]")
        return 1

    if json_output:
        import json

        print(json.dumps(result, indent=2, default=str))
    else:
        # Display response
        console.print(
            Panel(
                Markdown(result["response"]),
                title=f"🤖 Assistant (confidence: {result['confidence']:.0%})",
                border_style="blue",
            )
        )

        # Display suggestions if any
        if result.get("suggestions"):
            console.print("\n[bold cyan]Suggested Commands:[/bold cyan]")
            for i, sug in enumerate(result["suggestions"][:3], 1):
                safety_color = {"safe": "green", "caution": "yellow", "dangerous": "red"}.get(
                    sug["safety_level"], "white"
                )

                console.print(f"  {i}. [bold]{sug['command']}[/bold]")
                console.print(f"     {sug['description']}")
                console.print(
                    f"     [dim]confidence: {sug['confidence']:.0%}, safety: [{safety_color}]{sug['safety_level']}[/{safety_color}][/dim]\n"
                )

    return 0


async def _run_interactive(assistant: _AssistantLike) -> int:
    """Run interactive conversational session"""

    console.print(
        Panel.fit(
            "[bold green]🤖 B-OS Intelligent Assistant[/bold green]\n"
            "[dim]Natural language interface for B-OS management[/dim]\n\n"
            "Type your questions or commands.\n"
            "Use [bold]exit[/bold] or [bold]quit[/bold] to exit.",
            border_style="green",
        )
    )

    session_id = None

    while True:
        try:
            # Get user input
            user_input = console.input("\n[bold blue]You:[/bold blue] ").strip()

            if not user_input:
                continue

            if user_input.lower() in ("exit", "quit", "bye"):
                console.print("[dim]Goodbye! 👋[/dim]")
                break

            # Process query
            with console.status("[bold green]Thinking..."):
                result = await assistant.process_query(user_input, session_id)

            if not result.get("success"):
                console.print(f"[red]Error: {result.get('error', 'Unknown error')}[/red]")
                continue

            # Update session ID
            session_id = result.get("session_id")

            # Display response
            console.print(f"\n[bold green]Assistant:[/bold green] {result['response']}")

            # Display suggestions
            if result.get("suggestions"):
                console.print("\n[dim]Suggested commands:[/dim]")
                for sug in result["suggestions"][:2]:
                    console.print(f"  • [cyan]{sug['command']}[/cyan] - {sug['description']}")

        except KeyboardInterrupt:
            console.print("\n[dim]Goodbye! 👋[/dim]")
            break
        except EOFError:
            break

    return 0


# Synchronous wrapper for CLI entry point
def handle_assistant_sync(args: argparse.Namespace) -> int:
    """Synchronous wrapper for handle_assistant"""
    return asyncio.run(handle_assistant(args))
