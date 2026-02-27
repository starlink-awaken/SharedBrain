#!/usr/bin/env python3
"""
Dreaming Mode — SharedBrain 梦境模式

Passive consolidation: scan recent learnings and memories, surface patterns
and weak connections for reinforcement. Runs offline without triggering
full evolution cycles.
"""

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
LEARNINGS_DIR = ROOT_DIR / "07-memory" / "06-learnings"
STATE_DIR = ROOT_DIR / "07-memory" / "02-state"


def dream() -> dict:
    """Surface patterns from recent learnings."""
    learnings = list(LEARNINGS_DIR.glob("*.md")) if LEARNINGS_DIR.exists() else []
    recent = sorted(learnings, key=lambda p: p.stat().st_mtime, reverse=True)[:10]

    patterns: list[str] = []
    for f in recent:
        try:
            text = f.read_text(encoding="utf-8")
            # Extract first non-frontmatter heading as a pattern seed
            for line in text.splitlines():
                stripped = line.strip()
                if stripped.startswith("# ") and not stripped.startswith("---"):
                    patterns.append(stripped[2:])
                    break
        except Exception:
            continue

    return {
        "mode": "dream",
        "scanned_learnings": len(recent),
        "pattern_seeds": patterns,
        "status": "complete",
        "note": "Passive consolidation cycle finished. Patterns surfaced for next evolution.",
    }


if __name__ == "__main__":
    result = dream()
    print(json.dumps(result, ensure_ascii=False, indent=2))
