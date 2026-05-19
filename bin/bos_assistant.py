from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Bos Assistant ≡ Module
# 内涵 ≝ {Bos, Assistant}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, BosAssistant)}
# 功能 ⊢ {Bos_Assistant, Init_Bos, Validate_Assistant}
# =============================================================================

# ---
# Type: Tool
# Layer: L0
# Domain: CLI
# Status: ACTIVE
# Version: 2.0.0
# Owner: '@Prime'
# Summary: 'B-OS Intelligent Assistant - Natural Language CLI Interface'
# ---
"""B-OS Intelligent Assistant - Natural Language CLI Interface.

Usage:
    bos_assistant.py "query"
    bos_assistant.py --interactive
    bos_assistant.py --status
"""


import asyncio
import importlib.util
import sys
from collections.abc import Callable
from pathlib import Path


def _load_bootstrap_helper() -> Callable[[], Path]:
    """Load the shared CLI bootstrap helper for direct script execution."""
    bootstrap_path = Path(__file__).resolve().with_name("bos_cli").joinpath("bootstrap.py")
    spec = importlib.util.spec_from_file_location("bos_cli_bootstrap", bootstrap_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.ensure_project_root_on_sys_path


if __name__ == "__main__" and __package__ is None:
    _load_bootstrap_helper()()

from bin.bos_tool import BOSCLI, exit_codes  # noqa: E402


async def handle_status(assistant, cli: BOSCLI) -> int:
    """Handle status command."""
    cli.info("B-OS Assistant Status:")
    cli.info(f"  Provider: {assistant.llm_provider}")
    cli.info(f"  Model: {assistant.model_name}")
    cli.info(f"  Initialized: {assistant._initialized}")
    cli.info(f"  Queries processed: {assistant._performance_stats['queries_processed']}")
    cli.info(f"  Avg response time: {assistant._performance_stats['avg_response_time']:.3f}s")
    return exit_codes.OK


async def handle_interactive(assistant, cli: BOSCLI) -> int:
    """Handle interactive mode."""
    cli.info("🤖 B-OS Intelligent Assistant")
    cli.info("Type 'exit' or 'quit' to exit\n")

    while True:
        try:
            query = input("You: ").strip()
            if query.lower() in ("exit", "quit"):
                break
            if not query:
                continue

            result = await assistant.process_query(query)

            if result.get("success"):
                cli.info(f"\nAssistant: {result['response']}\n")

                if result.get("suggestions"):
                    cli.info("Suggested commands:")
                    for i, sug in enumerate(result["suggestions"][:3], 1):
                        cli.info(f"  {i}. {sug['command']}")
                        cli.info(
                            f"     {sug['description']} (confidence: {sug['confidence']:.0%})"
                        )
                    cli.info("")
            else:
                cli.error(f"\nError: {result.get('error', 'Unknown error')}\n")

        except KeyboardInterrupt:
            cli.info("\nGoodbye!")
            break
        except EOFError:
            break

    return exit_codes.OK


async def handle_query(assistant, cli: BOSCLI, query: str) -> int:
    """Handle single query."""
    result = await assistant.process_query(query)

    if result.get("success"):
        cli.info(result['response'])

        if result.get("suggestions"):
            cli.info("\nSuggested commands:")
            for sug in result["suggestions"][:3]:
                cli.info(f"  - {sug['command']}: {sug['description']}")
        return exit_codes.OK
    else:
        cli.error(f"Error: {result.get('error', 'Unknown error')}")
        return exit_codes.ERROR


async def main() -> int:
    """Main entry point."""
    cli = BOSCLI(
        name="bos_assistant",
        description="B-OS Intelligent Assistant - Natural Language CLI Interface",
        version="2.0.0",
        epilog="""
Examples:
  %(prog)s "What's the system status?"
  %(prog)s --interactive
  %(prog)s --status
        """
    )

    cli.add_argument("query", nargs="?", help="Natural language query")
    cli.add_argument("-i", "--interactive", action="store_true", help="Interactive mode")
    cli.add_argument("--status", action="store_true", help="Show assistant status")

    args = cli.parse_args()

    # Import after path setup
    from organs.D_Logos.organs.llm_intelligent_assistant import LLMIntelligentAssistant

    assistant = LLMIntelligentAssistant()

    if not await assistant.initialize():
        cli.error("Failed to initialize assistant")
        return exit_codes.ERROR

    if args.status:
        return await handle_status(assistant, cli)
    elif args.interactive:
        return await handle_interactive(assistant, cli)
    elif args.query:
        return await handle_query(assistant, cli, args.query)
    else:
        cli.parser.print_help()
        return exit_codes.USAGE


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
