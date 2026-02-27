"""RFC lifecycle helper functions — retro writing, MemRL experience, SkillForge distiller."""

from __future__ import annotations

import json
import logging
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger(__name__)

_ROOT = Path(__file__).resolve().parents[3]


def write_retro_stub(rfc_id: str, *, root: Path | None = None) -> None:
    """Write a retrospective skeleton to 07-memory/06-learnings/."""
    base = root or _ROOT
    retro_dir = base / "07-memory/06-learnings"
    retro_dir.mkdir(parents=True, exist_ok=True)
    today = datetime.now().strftime("%Y%m%d")
    retro_file = retro_dir / f"retro-{rfc_id.lower()}-{today}.md"
    if retro_file.exists():
        return
    content = f"""---
Type: Knowledge
Status: DRAFT
Version: '1.0'
Owner: '@Prime'
Authority: 07-memory/INDEX.md
Created: '{datetime.now().strftime("%Y-%m-%d")}'
Layer: L4
RFC: {rfc_id}
---

# Retrospective: {rfc_id}

## What went well

## What could improve

## Key learnings

## Follow-up actions
"""
    try:
        retro_file.write_text(content, encoding="utf-8")
    except Exception:
        pass


def write_memrl_experience(rfc_id: str, title: str, cost_ecu: float, *, root: Path | None = None) -> None:
    """Append an experience entry to 07-memory/06-memrl/experiences.json (best-effort)."""
    base = root or _ROOT
    experiences_path = base / "07-memory/06-memrl/experiences.json"
    try:
        experiences_path.parent.mkdir(parents=True, exist_ok=True)
        if experiences_path.exists():
            try:
                entries: list[dict] = json.loads(experiences_path.read_text(encoding="utf-8"))
                if not isinstance(entries, list):
                    entries = []
            except Exception:
                entries = []
        else:
            entries = []

        today = datetime.now(tz=timezone.utc).strftime("%Y%m%d")
        new_entry: dict = {
            "id": f"exp-rfc-{rfc_id.lower()}-{today}",
            "intent_id": rfc_id.upper(),
            "action": f"Complete {rfc_id.upper()}: {title}",
            "result": f"RFC completed. Retro written. ECU cost: {cost_ecu}",
            "feedback": 0.9,
            "utility": 0.85,
            "duration_seconds": 0.0,
            "created_at": datetime.now(tz=timezone.utc).isoformat(),
        }
        entries.append(new_entry)

        tmp_fd, tmp_path_str = tempfile.mkstemp(
            dir=str(experiences_path.parent), suffix=".json.tmp"
        )
        tmp_path = Path(tmp_path_str)
        try:
            with open(tmp_fd, "w", encoding="utf-8") as fh:
                json.dump(entries, fh, indent=2, ensure_ascii=False)
                fh.write("\n")
            tmp_path.replace(experiences_path)
        except Exception:
            try:
                tmp_path.unlink(missing_ok=True)
            except Exception:
                pass
            raise
    except Exception as exc:
        logger.warning("MemRL experience write failed (non-fatal): %s", exc)


def trigger_skillforge_distiller() -> None:
    """Launch skillforge_distiller.py as a non-blocking subprocess (best-effort)."""
    distiller_path = _ROOT / "07-memory/06-learnings/skillforge_distiller.py"
    if not distiller_path.exists():
        logger.warning("SkillForge distiller not found at %s — skipping", distiller_path)
        return
    try:
        subprocess.Popen(
            [sys.executable, str(distiller_path)],
            cwd=str(_ROOT),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception as exc:
        logger.warning("SkillForge distiller launch failed (non-fatal): %s", exc)
