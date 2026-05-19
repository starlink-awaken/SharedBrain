# ---
# domain: shared-brain-bos
# layer: tool
# status: active
# ---
from __future__ import annotations


def render_federation_guide_text(payload: dict[str, object]) -> str:
    next_actions = "\n".join(f"- {str(item)}" for item in payload["next_actions"])
    checks = "\n".join(f"- {str(item)}" for item in payload["health_checks"])
    return (
        "Federation Guide\n"
        "================\n"
        f"Default tier : {payload['default_tier']}\n"
        f"Choose when  : {payload['choose_when']}\n"
        f"Promotion    : {payload['promotion_boundary']}\n"
        f"Rollback     : {payload['rollback_target']}\n"
        f"Proof        : {payload['proof_artifact']}\n\n"
        f"Next check   : {payload['doctor_command']}\n\n"
        "Do these next:\n"
        f"{next_actions}\n\n"
        "Trust checks:\n"
        f"{checks}\n"
    )
