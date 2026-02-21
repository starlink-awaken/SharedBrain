#!/usr/bin/env python3
"""
Synapse Tool v1 - SSOT snapshot binding and synchronization.

Commands:
  bind   --source <path> --snapshot <path> [--mode Strict|Loose|TwoWay]
  check  <path>
  pull   <path>
  push   <path>
  status

Core contract: RFC_SYNAPSE_PROTOCOL_v1.md
"""

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple


VALID_MODES = {"Strict", "Loose", "TwoWay"}


class SynapseError(RuntimeError):
    pass


class FileHandler:
    @staticmethod
    def read_text(path: Path) -> str:
        return path.read_text(encoding="utf-8")

    @staticmethod
    def write_text(path: Path, content: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    @staticmethod
    def split_frontmatter(content: str) -> Tuple[Optional[str], str, bool]:
        lines = content.splitlines(keepends=True)
        if not lines:
            return None, "", False

        if lines[0].strip() != "---":
            return None, content, False

        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                frontmatter = "".join(lines[1:idx])
                body = "".join(lines[idx + 1 :])
                return frontmatter, body, True

        raise SynapseError("invalid frontmatter: missing closing delimiter")

    @staticmethod
    def _unquote(value: str) -> str:
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            return value[1:-1]
        return value

    def _parse_synapse_block(
        self, frontmatter: str, required: bool = True
    ) -> Optional[Dict[str, str]]:
        lines = frontmatter.splitlines()
        synapse_start = None

        for idx, line in enumerate(lines):
            if line.strip() == "Synapse:" and not line.startswith((" ", "\t")):
                synapse_start = idx
                break

        if synapse_start is None:
            if required:
                raise SynapseError("missing Synapse block in frontmatter")
            return None

        data: Dict[str, str] = {}
        idx = synapse_start + 1
        while idx < len(lines):
            line = lines[idx]
            if not line.startswith((" ", "\t")):
                break

            stripped = line.strip()
            if stripped and ":" in stripped:
                key, value = stripped.split(":", 1)
                data[key.strip()] = self._unquote(value.strip())

            idx += 1

        required_fields = {"source", "mode", "last_sync", "hash"}
        missing = sorted(required_fields - set(data.keys()))
        if missing:
            raise SynapseError(f"invalid Synapse block: missing fields {', '.join(missing)}")

        return {
            "source": data["source"],
            "mode": data["mode"],
            "last_sync": data["last_sync"],
            "hash": data["hash"],
        }

    def extract_synapse(self, path: Path, required: bool = True) -> Optional[Dict[str, str]]:
        content = self.read_text(path)
        frontmatter, _, has_frontmatter = self.split_frontmatter(content)
        if not has_frontmatter:
            if required:
                raise SynapseError(f"{path}: missing frontmatter")
            return None

        assert frontmatter is not None
        return self._parse_synapse_block(frontmatter, required=required)

    @staticmethod
    def build_synapse_block(metadata: Dict[str, str]) -> str:
        lines = [
            "Synapse:",
            f"  source: {json.dumps(metadata['source'])}",
            f"  mode: {json.dumps(metadata['mode'])}",
            f"  last_sync: {json.dumps(metadata['last_sync'])}",
            f"  hash: {json.dumps(metadata['hash'])}",
        ]
        return "\n".join(lines) + "\n"

    def get_snapshot_payload(self, path: Path) -> str:
        content = self.read_text(path)
        frontmatter, body, has_frontmatter = self.split_frontmatter(content)
        if not has_frontmatter:
            raise SynapseError(f"{path}: missing frontmatter")

        assert frontmatter is not None
        self._parse_synapse_block(frontmatter, required=True)
        return body

    def write_snapshot(
        self,
        path: Path,
        metadata: Dict[str, str],
        payload: str,
        allow_create: bool = False,
    ) -> None:
        if path.exists() and not allow_create:
            self.extract_synapse(path, required=True)

        if not path.exists() and not allow_create:
            raise SynapseError(f"{path}: snapshot file does not exist")

        synapse_block = self.build_synapse_block(metadata)
        content = f"---\n{synapse_block}---\n{payload}"
        self.write_text(path, content)


class ConflictDetector:
    @staticmethod
    def detect(
        baseline_source_hash: str,
        current_source_hash: str,
        baseline_snapshot_hash: str,
        current_snapshot_hash: str,
    ) -> Dict[str, object]:
        changed_source = current_source_hash != baseline_source_hash
        changed_snapshot = current_snapshot_hash != baseline_snapshot_hash

        if changed_source and changed_snapshot:
            state = "CONFLICT"
        elif changed_source or changed_snapshot:
            state = "DRIFT"
        else:
            state = "SYNCED"

        return {
            "state": state,
            "changed_source": changed_source,
            "changed_snapshot": changed_snapshot,
        }


class SynapseManager:
    def __init__(self, root_dir: Optional[Path] = None):
        if root_dir is None:
            root_dir = Path(__file__).resolve().parent.parent.parent

        self.root_dir = Path(root_dir).resolve()
        self.file_handler = FileHandler()
        self.conflict_detector = ConflictDetector()
        self.index_path = self.root_dir / ".synapse" / "index.json"
        self.index = self._load_index()

    @staticmethod
    def _timestamp() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _sha256(content: str) -> str:
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def _load_index(self) -> Dict[str, object]:
        if not self.index_path.exists():
            return {"version": 1, "bindings": {}}

        try:
            data = json.loads(self.index_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise SynapseError(f"index parse failed (fail-closed): {exc}") from exc

        if (
            not isinstance(data, dict)
            or "bindings" not in data
            or not isinstance(data["bindings"], dict)
        ):
            raise SynapseError("index schema invalid (fail-closed)")

        return data

    def _save_index(self) -> None:
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        self.index["updated_at"] = self._timestamp()
        self.index_path.write_text(
            json.dumps(self.index, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def _resolve_path(self, raw_path: str) -> Path:
        candidate = Path(raw_path).expanduser()
        if candidate.is_absolute():
            return candidate.resolve()
        return (self.root_dir / candidate).resolve()

    def _to_stored_path(self, path: Path) -> str:
        resolved = path.resolve()
        try:
            return str(resolved.relative_to(self.root_dir)).replace("\\", "/")
        except ValueError:
            return str(resolved)

    def _validate_mode(self, mode: str) -> str:
        if mode not in VALID_MODES:
            raise SynapseError(f"invalid mode: {mode}")
        return mode

    def _require_binding(self, snapshot_key: str) -> Dict[str, object]:
        bindings = self.index.get("bindings", {})
        binding = bindings.get(snapshot_key)
        if binding is None:
            raise SynapseError(f"binding not found in index: {snapshot_key}")
        return binding

    def _write_binding(
        self,
        snapshot_key: str,
        source_key: str,
        mode: str,
        last_sync: str,
        source_hash: str,
        snapshot_hash: str,
        state: str,
    ) -> Dict[str, object]:
        existing = self.index["bindings"].get(snapshot_key, {})
        record = {
            "source": source_key,
            "snapshot": snapshot_key,
            "mode": mode,
            "last_sync": last_sync,
            "source_hash": source_hash,
            "snapshot_hash": snapshot_hash,
            "last_status": state,
            "created_at": existing.get("created_at", last_sync),
            "updated_at": self._timestamp(),
        }
        self.index["bindings"][snapshot_key] = record
        return record

    def bind(self, source: str, snapshot: str, mode: str = "Strict") -> Dict[str, object]:
        mode = self._validate_mode(mode)

        source_path = self._resolve_path(source)
        snapshot_path = self._resolve_path(snapshot)

        if not source_path.exists() or not source_path.is_file():
            raise SynapseError(f"source file not found: {source_path}")

        source_content = self.file_handler.read_text(source_path)
        source_hash = self._sha256(source_content)
        now = self._timestamp()

        source_key = self._to_stored_path(source_path)
        snapshot_key = self._to_stored_path(snapshot_path)

        metadata = {
            "source": source_key,
            "mode": mode,
            "last_sync": now,
            "hash": source_hash,
        }

        self.file_handler.write_snapshot(snapshot_path, metadata, source_content, allow_create=True)
        snapshot_hash = self._sha256(self.file_handler.get_snapshot_payload(snapshot_path))

        record = self._write_binding(
            snapshot_key=snapshot_key,
            source_key=source_key,
            mode=mode,
            last_sync=now,
            source_hash=source_hash,
            snapshot_hash=snapshot_hash,
            state="SYNCED",
        )
        self._save_index()
        return record

    def check(self, snapshot: str) -> Dict[str, object]:
        snapshot_path = self._resolve_path(snapshot)
        if not snapshot_path.exists() or not snapshot_path.is_file():
            raise SynapseError(f"snapshot file not found: {snapshot_path}")

        metadata = self.file_handler.extract_synapse(snapshot_path, required=True)
        assert metadata is not None

        mode = self._validate_mode(metadata["mode"])
        source_path = self._resolve_path(metadata["source"])

        snapshot_key = self._to_stored_path(snapshot_path)
        source_key = self._to_stored_path(source_path)
        binding = self._require_binding(snapshot_key)

        if binding.get("source") != metadata["source"] or binding.get("mode") != mode:
            raise SynapseError(f"metadata/index mismatch for snapshot: {snapshot_key}")

        baseline_source_hash = metadata["hash"]
        baseline_snapshot_hash = str(binding.get("snapshot_hash", ""))
        if not baseline_snapshot_hash:
            raise SynapseError(f"missing snapshot hash in index for: {snapshot_key}")

        if not source_path.exists() or not source_path.is_file():
            result = {
                "snapshot": snapshot_key,
                "source": source_key,
                "mode": mode,
                "state": "SOURCE_MISSING",
                "changed_source": True,
                "changed_snapshot": False,
                "source_hash": "",
                "snapshot_hash": self._sha256(
                    self.file_handler.get_snapshot_payload(snapshot_path)
                ),
                "baseline_source_hash": baseline_source_hash,
                "baseline_snapshot_hash": baseline_snapshot_hash,
            }
            self.index["bindings"][snapshot_key]["last_status"] = result["state"]
            self.index["bindings"][snapshot_key]["checked_at"] = self._timestamp()
            self._save_index()
            return result

        current_source_hash = self._sha256(self.file_handler.read_text(source_path))
        current_snapshot_hash = self._sha256(self.file_handler.get_snapshot_payload(snapshot_path))

        state = self.conflict_detector.detect(
            baseline_source_hash=baseline_source_hash,
            current_source_hash=current_source_hash,
            baseline_snapshot_hash=baseline_snapshot_hash,
            current_snapshot_hash=current_snapshot_hash,
        )

        result = {
            "snapshot": snapshot_key,
            "source": source_key,
            "mode": mode,
            "state": state["state"],
            "changed_source": state["changed_source"],
            "changed_snapshot": state["changed_snapshot"],
            "source_hash": current_source_hash,
            "snapshot_hash": current_snapshot_hash,
            "baseline_source_hash": baseline_source_hash,
            "baseline_snapshot_hash": baseline_snapshot_hash,
        }

        self.index["bindings"][snapshot_key]["last_status"] = result["state"]
        self.index["bindings"][snapshot_key]["checked_at"] = self._timestamp()
        self._save_index()
        return result

    def pull(self, snapshot: str) -> Dict[str, object]:
        status = self.check(snapshot)
        if status["state"] == "CONFLICT":
            raise SynapseError("conflict detected (fail-closed): manual resolution required")
        if status["state"] == "SOURCE_MISSING":
            raise SynapseError("source file missing: cannot pull")

        snapshot_path = self._resolve_path(snapshot)
        metadata = self.file_handler.extract_synapse(snapshot_path, required=True)
        assert metadata is not None

        source_path = self._resolve_path(metadata["source"])
        source_content = self.file_handler.read_text(source_path)
        source_hash = self._sha256(source_content)
        now = self._timestamp()

        updated_metadata = {
            "source": metadata["source"],
            "mode": metadata["mode"],
            "last_sync": now,
            "hash": source_hash,
        }

        self.file_handler.write_snapshot(
            snapshot_path, updated_metadata, source_content, allow_create=False
        )
        snapshot_hash = self._sha256(self.file_handler.get_snapshot_payload(snapshot_path))

        snapshot_key = self._to_stored_path(snapshot_path)
        source_key = self._to_stored_path(source_path)

        self._write_binding(
            snapshot_key=snapshot_key,
            source_key=source_key,
            mode=updated_metadata["mode"],
            last_sync=now,
            source_hash=source_hash,
            snapshot_hash=snapshot_hash,
            state="SYNCED",
        )
        self._save_index()

        return {
            "snapshot": snapshot_key,
            "source": source_key,
            "mode": updated_metadata["mode"],
            "state": "SYNCED",
            "last_sync": now,
        }

    def push(self, snapshot: str) -> Dict[str, object]:
        status = self.check(snapshot)
        if status["mode"] != "TwoWay":
            raise SynapseError("push is only allowed in TwoWay mode")
        if status["state"] == "CONFLICT":
            raise SynapseError("conflict detected (fail-closed): manual resolution required")
        if status["state"] == "SOURCE_MISSING":
            raise SynapseError("source file missing: cannot push")
        if status["changed_source"] and not status["changed_snapshot"]:
            raise SynapseError("source changed after last_sync: pull before push (fail-closed)")

        snapshot_path = self._resolve_path(snapshot)
        metadata = self.file_handler.extract_synapse(snapshot_path, required=True)
        assert metadata is not None

        source_path = self._resolve_path(metadata["source"])
        snapshot_payload = self.file_handler.get_snapshot_payload(snapshot_path)

        if not status["changed_snapshot"]:
            return {
                "snapshot": status["snapshot"],
                "source": status["source"],
                "mode": status["mode"],
                "state": "SYNCED",
                "last_sync": metadata["last_sync"],
                "message": "no snapshot changes to push",
            }

        source_path.parent.mkdir(parents=True, exist_ok=True)
        self.file_handler.write_text(source_path, snapshot_payload)

        source_hash = self._sha256(snapshot_payload)
        now = self._timestamp()

        updated_metadata = {
            "source": metadata["source"],
            "mode": metadata["mode"],
            "last_sync": now,
            "hash": source_hash,
        }

        self.file_handler.write_snapshot(
            snapshot_path, updated_metadata, snapshot_payload, allow_create=False
        )
        snapshot_hash = self._sha256(self.file_handler.get_snapshot_payload(snapshot_path))

        snapshot_key = self._to_stored_path(snapshot_path)
        source_key = self._to_stored_path(source_path)

        self._write_binding(
            snapshot_key=snapshot_key,
            source_key=source_key,
            mode=updated_metadata["mode"],
            last_sync=now,
            source_hash=source_hash,
            snapshot_hash=snapshot_hash,
            state="SYNCED",
        )
        self._save_index()

        return {
            "snapshot": snapshot_key,
            "source": source_key,
            "mode": updated_metadata["mode"],
            "state": "SYNCED",
            "last_sync": now,
        }

    def status(self) -> List[Dict[str, object]]:
        rows: List[Dict[str, object]] = []
        bindings = self.index.get("bindings", {})

        for snapshot_key in sorted(bindings.keys()):
            try:
                checked = self.check(snapshot_key)
                rows.append(
                    {
                        "snapshot": checked["snapshot"],
                        "source": checked["source"],
                        "mode": checked["mode"],
                        "state": checked["state"],
                    }
                )
            except SynapseError as exc:
                binding = bindings[snapshot_key]
                rows.append(
                    {
                        "snapshot": snapshot_key,
                        "source": binding.get("source", ""),
                        "mode": binding.get("mode", ""),
                        "state": "ERROR",
                        "error": str(exc),
                    }
                )

        return rows


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Synapse Tool v1")
    parser.add_argument(
        "--root",
        help="Override repository root directory (defaults to script-inferred root)",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    bind_parser = subparsers.add_parser("bind", help="Establish a source<->snapshot binding")
    bind_parser.add_argument("--source", required=True, help="Source file path")
    bind_parser.add_argument("--snapshot", required=True, help="Snapshot file path")
    bind_parser.add_argument(
        "--mode",
        default="Strict",
        choices=sorted(VALID_MODES),
        help="Binding mode",
    )

    check_parser = subparsers.add_parser("check", help="Verify a snapshot consistency")
    check_parser.add_argument("path", help="Snapshot file path")

    pull_parser = subparsers.add_parser("pull", help="Sync source to snapshot")
    pull_parser.add_argument("path", help="Snapshot file path")

    push_parser = subparsers.add_parser("push", help="Sync snapshot back to source (TwoWay only)")
    push_parser.add_argument("path", help="Snapshot file path")

    subparsers.add_parser("status", help="List all bindings and drift state")
    return parser


def run_cli(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    manager = SynapseManager(root_dir=args.root)

    if args.command == "bind":
        result = manager.bind(source=args.source, snapshot=args.snapshot, mode=args.mode)
        print(
            f"BIND {result['snapshot']} -> {result['source']} [{result['mode']}] {result['last_status']}"
        )
        return 0

    if args.command == "check":
        result = manager.check(args.path)
        print(
            f"CHECK {result['snapshot']} state={result['state']} "
            f"source_changed={result['changed_source']} snapshot_changed={result['changed_snapshot']}"
        )
        return 0 if result["state"] in {"SYNCED", "DRIFT"} else 1

    if args.command == "pull":
        result = manager.pull(args.path)
        print(f"PULL {result['snapshot']} state={result['state']} last_sync={result['last_sync']}")
        return 0

    if args.command == "push":
        result = manager.push(args.path)
        print(f"PUSH {result['snapshot']} state={result['state']} last_sync={result['last_sync']}")
        return 0

    if args.command == "status":
        rows = manager.status()
        if not rows:
            print("STATUS no bindings found")
            return 0

        for row in rows:
            if row["state"] == "ERROR":
                print(
                    f"STATUS {row['snapshot']} mode={row['mode']} state={row['state']} error={row['error']}"
                )
            else:
                print(
                    f"STATUS {row['snapshot']} mode={row['mode']} state={row['state']} source={row['source']}"
                )
        return 0

    parser.print_help()
    return 1


def main(argv: Optional[List[str]] = None) -> int:
    try:
        return run_cli(argv)
    except SynapseError as exc:
        print(f"ERROR: {exc}")
        return 1
    except Exception as exc:
        print(f"FATAL: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
