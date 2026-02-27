"""Dev / debug / analysis command handlers.

Commands: synapse, visualize/show/graph, gcpp, bus, metabolize, evolve
"""
import json
import sys


def _synapse(args, ctx):
    """V5.2: Synaptic Persistence + governance check (two-part output)."""
    root = ctx['root']
    C_RED = ctx['C_RED']
    C_RESET = ctx['C_RESET']
    parts = []
    try:
        scripts_dir = str(root / "10-support/01-scripts")
        if scripts_dir not in sys.path:
            sys.path.append(scripts_dir)
        from synapse_extractor import extract_synapses  # noqa: PLC0415
        res = extract_synapses(str(root / "07-memory/02-state/event_log.json"))
        parts.append(json.dumps(res, indent=2))
    except Exception as e:
        parts.append(f"{C_RED}✗ Synapse Extraction Failure: {e}{C_RESET}")
    # Always append governance check (matches original behaviour)
    parts.append(ctx['bridge'].check())
    return "\n".join(parts)


def _visualize(args, ctx):
    return ctx['bridge'].visualize()


def _gcpp(args, ctx):
    """RFC-033: GCPP Resonance Engine."""
    root = ctx['root']
    C_GREEN = ctx['C_GREEN']
    C_RED = ctx['C_RED']
    C_RESET = ctx['C_RESET']
    try:
        scripts_dir = str(root / "10-support/01-scripts")
        if scripts_dir not in sys.path:
            sys.path.append(scripts_dir)
        from resonance_engine import ResonanceEngine  # noqa: PLC0415
        engine = ResonanceEngine()
        engine.run()
        return f"{C_GREEN}✓ GCPP Resonance Wave Complete{C_RESET}"
    except Exception as e:
        return f"{C_RED}✗ GCPP Failure: {e}{C_RESET}"


def _bus(args, ctx):
    m_type = args[0] if args else "NEURAL_PULSE"
    payload = args[1] if len(args) > 1 else "{}"
    return ctx['bridge'].bus(m_type, payload)


def _metabolize(args, ctx):
    return ctx['bridge'].metabolize()


def _evolve(args, ctx):
    if args:
        return ctx['bridge'].evolve(args[0])
    return ctx['bridge'].evolve()


DEV_COMMANDS = {
    # synapse
    "synapse": _synapse, "突触": _synapse,
    # visualize / show / graph
    "visualize": _visualize, "show": _visualize,
    "展示": _visualize, "可视化": _visualize, "graph": _visualize,
    # gcpp / resonance propagate
    "gcpp": _gcpp, "共振": _gcpp, "propagate": _gcpp,
    # bus / event inject
    "bus": _bus, "总线": _bus, "inject": _bus,
    # metabolize
    "metabolize": _metabolize, "代谢": _metabolize,
    # evolve / promote
    "evolve": _evolve, "进化": _evolve, "promote": _evolve,
}
