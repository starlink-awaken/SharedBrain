#!/usr/bin/env python3
"""
BOS Assistant - Natural Language CLI Interface

Usage:
    bos_assistant.py "query"
    bos_assistant.py --interactive
    bos_assistant.py --status
"""

import argparse
import asyncio
import importlib.util
import sys
from collections.abc import Callable
from pathlib import Path


def _load_bootstrap_helper() -> Callable[[], None]:
    bootstrap_path = Path(__file__).resolve().with_name("bos_cli").joinpath("bootstrap.py")
    spec = importlib.util.spec_from_file_location("bos_cli_bootstrap", bootstrap_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.ensure_project_root_on_sys_path


async def main() -> None:
    parser = argparse.ArgumentParser(description="B-OS Intelligent Assistant")
    parser.add_argument("query", nargs="?", help="Natural language query")
    parser.add_argument("-i", "--interactive", action="store_true", help="Interactive mode")
    parser.add_argument("--status", action="store_true", help="Show assistant status")

    args = parser.parse_args()

    ensure_project_root_on_sys_path = _load_bootstrap_helper()
    ensure_project_root_on_sys_path()

    from organs.D_Logos.organs.llm_intelligent_assistant import LLMIntelligentAssistant

    assistant = LLMIntelligentAssistant()

    if not await assistant.initialize():
        print("Failed to initialize assistant", file=sys.stderr)
        sys.exit(1)

    if args.status:
        print("B-OS Assistant Status:")
        print(f"  Provider: {assistant.llm_provider}")
        print(f"  Model: {assistant.model_name}")
        print(f"  Initialized: {assistant._initialized}")
        print(f"  Queries processed: {assistant._performance_stats['queries_processed']}")
        print(f"  Avg response time: {assistant._performance_stats['avg_response_time']:.3f}s")
        return

    if args.interactive:
        print("🤖 B-OS Intelligent Assistant")
        print("Type 'exit' or 'quit' to exit\n")

        while True:
            try:
                query = input("You: ").strip()
                if query.lower() in ("exit", "quit"):
                    break
                if not query:
                    continue

                result = await assistant.process_query(query)

                if result.get("success"):
                    print(f"\nAssistant: {result['response']}\n")

                    if result.get("suggestions"):
                        print("Suggested commands:")
                        for i, sug in enumerate(result["suggestions"][:3], 1):
                            print(f"  {i}. {sug['command']}")
                            print(
                                f"     {sug['description']} (confidence: {sug['confidence']:.0%})"
                            )
                        print()
                else:
                    print(f"\nError: {result.get('error', 'Unknown error')}\n")

            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except EOFError:
                break

    elif args.query:
        result = await assistant.process_query(args.query)

        if result.get("success"):
            print(result["response"])

            if result.get("suggestions"):
                print("\nSuggested commands:")
                for sug in result["suggestions"][:3]:
                    print(f"  - {sug['command']}: {sug['description']}")
        else:
            print(f"Error: {result.get('error', 'Unknown error')}", file=sys.stderr)
            sys.exit(1)
    else:
        parser.print_help()


if __name__ == "__main__":
    asyncio.run(main())
