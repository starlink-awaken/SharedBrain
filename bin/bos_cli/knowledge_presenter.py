# ---
# domain: shared-brain-bos
# layer: tool
# status: active
# ---
from __future__ import annotations


def render_knowledge_guide_text(payload: dict[str, object]) -> str:
    next_actions = "\n".join(f"- {str(item)}" for item in payload["next_actions"])
    return (
        "Knowledge Guide\n"
        "===============\n"
        f"Goal       : {payload['goal']}\n"
        f"Next check : {payload['doctor_command']}\n"
        f"Use memory : {payload['memory_command']}\n"
        f"Use health : {payload['health_command']}\n"
        f"Use history: {payload['history_command']}\n\n"
        "Do these next:\n"
        f"{next_actions}\n"
    )
