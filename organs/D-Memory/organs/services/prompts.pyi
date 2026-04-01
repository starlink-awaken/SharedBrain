from typing import Any

MEMORY_SIFTER_SYSTEM_PROMPT: str

def build_sifter_user_prompt(query: str, nodes: list[dict[str, Any]]) -> str: ...
