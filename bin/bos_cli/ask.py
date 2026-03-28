"""
---
Type: Tool
Status: ACTIVE
Version: 2.0.0
Owner: "@Builder"
Layer: L0
Summary: "bos ask — natural language interface to B-OS with LLM-based intent classification."
Tags:
  - cli
  - ask
  - nlp
  - routing
  - llm
Authority: bin/bos_cli/AGENTS.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Ask ≡ Module
# 内涵 ≝ {NLRouter, handle_ask, register_ask_parser}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Ask)}
# 功能 ⊢ {Route_NL, Handle_Ask, Register_Parser}
# =============================================================================
import json
import re
import sys

import click

from .api_client import DaemonConnectionError, bos_call, make_request
from .ui import console, print_error, print_info

# ---------------------------------------------------------------------------
# Natural-language router
# ---------------------------------------------------------------------------


class NLRouter:
    """Map natural-language queries to ``(method, path_or_uri)`` pairs.

    The routing table uses regex patterns (case-insensitive).  The *first*
    match wins.  Unknown queries fall back to ``GET /health``.

    Example::

        router = NLRouter()
        method, uri = router.route("show system health")
        assert (method, uri) == ("GET", "/health")
    """

    # (pattern, method, path_or_uri) — first match wins
    ROUTING_TABLE: list[tuple[str, str, str]] = [
        (r"(health|status|how\s+is|running|is\s+.*up)", "GET", "/health"),
        (r"(balance|eu\b|energy\s+unit|economy)", "POST", "bos://economy/ledger/balance"),
        (r"(worker|swarm|agent|radar)", "POST", "bos://execution/swarm/radar"),
        (r"(task|submit|run|execute|analyze|analyse)", "POST", "bos://execution/intent/digest"),
        (r"(memory|remember|fact|knowledge)", "POST", "bos://memory/fact_graph/query"),
        (r"(log|recent|history|what\s+happened)", "POST", "bos://execution/log"),
    ]

    _COMPILED: list[tuple[re.Pattern[str], str, str]] | None = None

    def __init__(self) -> None:
        if NLRouter._COMPILED is None:
            NLRouter._COMPILED = [
                (re.compile(pat, re.IGNORECASE), method, path)
                for pat, method, path in self.ROUTING_TABLE
            ]

    # ------------------------------------------------------------------
    def route(self, text: str) -> tuple[str, str]:
        """Return ``(method, path)`` for *text*.

        Args:
            text: Raw natural-language query.

        Returns:
            Tuple of HTTP method and path/URI, e.g. ``("GET", "/health")``.
            Falls back to ``("GET", "/health")`` if no pattern matches.
        """
        assert self._COMPILED is not None
        for compiled_pat, method, path in self._COMPILED:
            if compiled_pat.search(text):
                return method, path
        return "GET", "/health"


# ---------------------------------------------------------------------------
# CLI handler
# ---------------------------------------------------------------------------


async def _classify_with_llm(query: str) -> dict:
    """Classify intent using LLMIntentClassifier.
    
    Args:
        query: Natural language query.
        
    Returns:
        Classification result dictionary.
    """
    try:
        from nucleus.Z_Spore.archetypes.intent_classifier_llm import LLMIntentClassifier
        from organs.D_Execution.organs.llm.intent_adapter import create_intent_classifier
        
        # Create LLM-powered classifier
        llm_provider = create_intent_classifier()
        classifier = LLMIntentClassifier(llm=llm_provider)
        
        result = await classifier.classify(query)
        return {
            "intent": result.intent.name,
            "confidence": result.confidence,
            "entities": result.entities,
            "method": result.method,
        }
    except ImportError as e:
        return {"intent": "UNKNOWN", "confidence": 0.0, "error": str(e), "method": "fallback"}


def handle_ask(args: object) -> None:
    """Handle ``bos ask "<natural language query>" [--json]``.

    Workflow:
    1. Classify intent using LLMIntentClassifier (hybrid rules + LLM).
    2. Route to the appropriate BOS endpoint via :class:`NLRouter`.
    3. Display the result with rich formatting or raw JSON.

    Args:
        args: Parsed argument namespace.  Expected attributes:
              ``query`` (str), ``json`` (bool).
    """
    import asyncio
    
    query: str = getattr(args, "query", "")
    as_json: bool = getattr(args, "json", False)
    use_llm: bool = getattr(args, "llm", True)

    if not query:
        print_error('No query provided. Usage: bos ask "What is my EU balance?"')
        sys.exit(1)

    # --- classify intent ------------------------------------------------
    if use_llm:
        try:
            classification = asyncio.run(_classify_with_llm(query))
            complexity_label = f"{classification['intent']}({classification['confidence']:.2f})"
        except (RuntimeError, TypeError, ValueError) as e:
            complexity_label = f"error: {e}"
    else:
        # Fallback to simple rule-based
        complexity_label = "rule-based"

    # --- route to endpoint ----------------------------------------------
    router = NLRouter()
    method, target = router.route(query)

    # --- fetch associative insights (RFC-030) ---------------------------
    assoc_hints = []
    if complexity_label in ("high", "complex"):
        try:
            assoc_data = bos_call(
                "bos://execution/association/trigger", {"intent": query, "complexity": 0.9}
            )
            if assoc_data.get("status") == "success":
                assoc_hints = assoc_data.get("hints", [])
        except (DaemonConnectionError, OSError, ValueError):
            pass

    if not as_json:
        console.print(
            f"[dim]🔍 Query:[/] [cyan]{query}[/]  "
            f"[dim]complexity=[/][yellow]{complexity_label}[/]  "
            f"[dim]→[/] [green]{method} {target}[/]"
        )
        if assoc_hints:
            console.rule("[bold magenta]🌌 Cross-Context Associations[/]")
            for hint in assoc_hints:
                console.print(f"  {hint}")
            console.print("[dim]Use 'bos association feedback --help' to rate these insights.[/]\n")

    # --- call daemon ----------------------------------------------------
    try:
        if method == "GET":
            data = make_request(target)
        elif target.startswith("bos://"):
            payload: dict = {"intent": query}
            data = bos_call(target, payload)
        else:
            payload: dict = {"intent": query}
            data = make_request(target, method="POST", payload=payload)
    except DaemonConnectionError as exc:
        print_error(str(exc))
        print_info(
            "Hint: Start the daemon with "
            '`PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" '
            "uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420`"
        )
        sys.exit(1)
    except (OSError, ValueError) as exc:
        print_error(f"Request failed: {exc}")
        sys.exit(1)

    # --- display result -------------------------------------------------
    if as_json:
        click.echo(json.dumps(data, indent=2, default=str))
    else:
        _render_response(query, method, target, data)


def _render_response(query: str, method: str, path: str, data: object) -> None:
    """Render a human-friendly response in the terminal."""
    console.rule(f"[bold cyan]B-OS Response[/] — [dim]{method} {path}[/]")

    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, (dict, list)):
                console.print(f"  [bold]{key}:[/]")
                console.print_json(json.dumps(value, default=str))
            else:
                console.print(f"  [bold]{key}:[/] {value}")
    elif isinstance(data, list):
        console.print_json(json.dumps(data, default=str))
    else:
        console.print(str(data))

    console.print()


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_ask_parser(subparsers: object) -> None:
    """Register the ``ask`` sub-command with *subparsers*.

    Args:
        subparsers: :class:`argparse._SubParsersAction` from the main parser.
    """
    ask_parser = subparsers.add_parser(
        "ask",
        help="Natural language interface to B-OS (LLM-powered intent classification)",
    )
    ask_parser.add_argument(
        "query",
        help='Natural-language query (e.g. "What is my EU balance?")',
    )
    ask_parser.add_argument(
        "--json",
        dest="json",
        action="store_true",
        default=False,
        help="Output raw JSON instead of formatted display",
    )
    ask_parser.add_argument(
        "--llm",
        dest="llm",
        action="store_true",
        default=True,
        help="Use LLM for intent classification (default: enabled)",
    )
    ask_parser.add_argument(
        "--no-llm",
        dest="llm",
        action="store_false",
        help="Disable LLM, use rule-based classification only",
    )
