# ---
# domain: scripts
# layer: tool
# status: active
# ---
"""增量同步跟踪器 — 追踪哪些文件已处理，只处理变更文件。"""
from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

TRACKER_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "personal_ingest"
TRACKER_FILE = TRACKER_DIR / "sync_tracker.json"


def _load_tracker() -> dict[str, Any]:
    """读取同步追踪状态。"""
    if not TRACKER_FILE.exists():
        return {"files": {}, "last_sync": None}
    try:
        return json.loads(TRACKER_FILE.read_text())
    except (json.JSONDecodeError, FileNotFoundError):
        return {"files": {}, "last_sync": None}


def _save_tracker(tracker: dict) -> None:
    """写入同步追踪状态。"""
    TRACKER_FILE.parent.mkdir(parents=True, exist_ok=True)
    TRACKER_FILE.write_text(json.dumps(tracker, ensure_ascii=False, indent=2))


def file_checksum(path: str | Path) -> str:
    """计算文件的 SHA256 校验和（用于检测变动）。"""
    content = Path(path).read_bytes()
    return hashlib.sha256(content).hexdigest()[:16]


def needs_sync(file_path: str | Path) -> bool:
    """检查文件是否需要同步（内容发生变化）。"""
    path = Path(file_path)
    if not path.exists():
        return False

    tracker = _load_tracker()
    file_entry = tracker["files"].get(str(path))
    current_hash = file_checksum(path)

    if file_entry and file_entry.get("checksum") == current_hash:
        return False
    return True


def mark_synced(file_path: str | Path) -> None:
    """标记文件为已同步。"""
    path = Path(file_path)
    if not path.exists():
        return

    tracker = _load_tracker()
    tracker["files"][str(path)] = {
        "checksum": file_checksum(path),
        "synced_at": datetime.now(UTC).isoformat(),
    }
    tracker["last_sync"] = datetime.now(UTC).isoformat()
    _save_tracker(tracker)


def get_changed_files(file_paths: list[str | Path]) -> list[Path]:
    """从文件列表中找出需要同步的。"""
    changed = []
    for fp in file_paths:
        p = Path(fp)
        if needs_sync(p):
            changed.append(p)
    return changed


def sync_summary() -> str:
    """生成同步状态摘要。"""
    tracker = _load_tracker()
    lines = [
        f"最后同步: {tracker.get('last_sync', '从未')}",
        f"已追踪文件: {len(tracker['files'])}",
    ]
    return "\n".join(lines)
