# ---
# domain: shared-brain-bos
# layer: tool
# status: active
# ---
from __future__ import annotations


def build_continuation_packet(
    *,
    branch_id: str,
    next_suggested_command: str,
    fix_hint: str,
) -> dict[str, str]:
    return {
        "branch_id": branch_id,
        "next_suggested_command": next_suggested_command,
        "fix_hint": fix_hint,
    }


def _render_items(items: object) -> str:
    values = items if isinstance(items, list) else []
    if not values:
        return "- none"
    return "\n".join(f"- {str(item)}" for item in values)


def render_doctor_text(payload: dict[str, object]) -> str:
    return (
        f"Journey: {payload['journey']}\n"
        f"Status: {payload['status']}\n\n"
        "Ready checks:\n"
        f"{_render_items(payload.get('ready_checks'))}\n\n"
        "Blocking findings:\n"
        f"{_render_items(payload.get('blocking_findings'))}\n\n"
        f"Next suggested command: {payload['next_suggested_command']}\n"
        f"Fix hint: {payload['fix_hint']}\n"
    )
