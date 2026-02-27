"""AI / brain execution command handlers.

Commands: ask, code, flow, complete
"""


def _ask(args, ctx):
    return ctx['bridge'].ask(" ".join(args))


def _code(args, ctx):
    if args:
        return ctx['bridge'].code(" ".join(args))
    return "Usage: code <script_content>"


def _flow(args, ctx):
    if args:
        return ctx['bridge'].flow(args[0])
    return "Usage: flow <sop_name>"


def _complete(args, ctx):
    tid = args[0] if args else "latest"
    fb = args[1] if len(args) > 1 else "accept"
    return ctx['bridge'].complete_task(tid, fb)


AI_COMMANDS = {
    # ask / query injection
    "ask": _ask, "提问": _ask, "ask_brain": _ask,
    # code execution
    "code": _code, "代码": _code,
    # flow / SOP execution
    "flow": _flow, "流程": _flow,
    # complete task
    "complete": _complete, "完成": _complete,
}
