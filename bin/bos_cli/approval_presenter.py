# ---
# domain: shared-brain-bos
# layer: tool
# status: active
# ---
from __future__ import annotations


def render_approval_guide_text(payload: dict[str, object]) -> str:
    next_actions = "\n".join(f"- {str(item)}" for item in payload["next_actions"])
    return (
        "Approval Guide\n"
        "==============\n"
        f"Use when   : {payload['choose_when']}\n"
        f"Primary cmd: {payload['primary_command']}\n"
        f"Next check : {payload['doctor_command']}\n"
        f"Fallback   : {payload['compat_command']}\n\n"
        "Do these next:\n"
        f"{next_actions}\n"
    )
