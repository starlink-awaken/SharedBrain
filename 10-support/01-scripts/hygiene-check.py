#!/usr/bin/env python3
import os
import re
from fnmatch import fnmatch
from pathlib import Path

import yaml

DEFAULT_IGNORE_DIRS = {
    ".git",
    ".venv",
    "node_modules",
    "__pycache__",
    ".brain",
    ".claude",
    ".obsidian",
    "99-backup",
    ".pytest_cache",
    ".ruff_cache",
    ".crush",
    ".sisyphus",
    ".idea",
}

ROOT = Path(".").resolve()
LAYEMAP_PATH = ROOT / ".layermap.yaml"
LEGACY_INDEX_EXCEPTIONS = {
    "08-infrastructure/01-hive/Inbox/readme.md",
    "08-infrastructure/01-hive/Archive/README.md",
    "08-infrastructure/05-archive/README.md",
    "00-origin/02-meta-arch/INDEX.md",
    "01-philosophy/03-theory/INDEX.md",
    "01-philosophy/03-theory/AGENTS.md",
}


def load_ignored_patterns() -> list[str]:
    patterns = []
    if LAYEMAP_PATH.exists():
        try:
            data = yaml.safe_load(LAYEMAP_PATH.read_text(encoding="utf-8")) or {}
            patterns.extend((data.get("exceptions", {}) or {}).get("ignored", []) or [])
        except Exception:
            # Fail-open to defaults; do not block audit.
            pass
    return patterns


def check_naming(path: Path) -> bool:
    name = path.name
    if name.startswith(".") or name.startswith("@"):
        return True
    # Allow UPPER_CASE core files at repository root.
    if len(path.parts) == 1 and path.suffix == ".md" and path.stem.isupper():
        return True
    return bool(re.match(r"^[a-z0-9-]+(\.[a-z0-9]+)?$", name))


def check_frontmatter(path: Path) -> bool:
    if path.suffix != ".md":
        return True
    try:
        content = path.read_text(encoding="utf-8")
    except Exception:
        return False

    if not content.startswith("---"):
        return False

    required = ["Status:", "Version:", "Owner:", "Created:", "Layer:", "Type:"]
    return all(field in content for field in required)


def should_ignore(rel_path: Path, ignored_patterns: list[str]) -> bool:
    rel = rel_path.as_posix()
    parts = set(rel_path.parts)

    if parts & DEFAULT_IGNORE_DIRS:
        return True

    for p in rel_path.parts:
        if p.startswith(".") and p not in {".", ".."} and p not in {".md"}:
            return True

    for pattern in ignored_patterns:
        if fnmatch(rel, pattern):
            return True
    return False


def is_high_signal(violation: str, rel_path: Path) -> bool:
    rel = rel_path.as_posix()
    if "/archive/" in rel or rel.startswith("09-output/02-archive/") or rel.startswith("99-backup/"):
        return False
    if rel.startswith("06-context/30-areas/rfc/active/packs/") and violation.startswith("[Naming]"):
        return False
    if rel.startswith("06-context/30-areas/rfc/active/"):
        return True
    if rel in {"README.md", "CONTRIBUTING.md", "SOUL.md", "METAX.md", "AGENTS.md", "OPERATOR.md"}:
        return True
    if violation.startswith("[Metadata]") or violation.startswith("[Structure]"):
        return True
    return False


def run_audit() -> int:
    ignored_patterns = load_ignored_patterns()
    print("🔍 Running SharedBrain System Hygiene Audit...")

    violations: list[str] = []
    high_signal: list[str] = []
    ignored_hits = 0
    scanned = 0

    for root, dirs, files in os.walk(ROOT):
        root_path = Path(root)
        rel_root = root_path.relative_to(ROOT)

        # Directory-level prune
        kept_dirs = []
        for d in dirs:
            rel_dir = rel_root / d if rel_root != Path(".") else Path(d)
            if should_ignore(rel_dir, ignored_patterns):
                ignored_hits += 1
            else:
                kept_dirs.append(d)
        dirs[:] = kept_dirs

        # Directory naming
        if rel_root != Path(".") and not should_ignore(rel_root, ignored_patterns):
            scanned += 1
            if not check_naming(rel_root):
                v = f"[Naming] Directory: {rel_root.as_posix()}"
                violations.append(v)
                if is_high_signal(v, rel_root):
                    high_signal.append(v)

        for file in files:
            rel_file = rel_root / file if rel_root != Path(".") else Path(file)
            if should_ignore(rel_file, ignored_patterns):
                ignored_hits += 1
                continue

            scanned += 1
            if not check_naming(rel_file):
                v = f"[Naming] File: {rel_file.as_posix()}"
                violations.append(v)
                if is_high_signal(v, rel_file):
                    high_signal.append(v)

            if not check_frontmatter(rel_file):
                v = f"[Metadata] Missing/Invalid Frontmatter: {rel_file.as_posix()}"
                violations.append(v)
                if is_high_signal(v, rel_file):
                    high_signal.append(v)

            rel_str = rel_file.as_posix()
            if (
                file.lower() in {"agents.md", "index.md", "readme.md"}
                and len(rel_file.parts) > 2
                and rel_str not in LEGACY_INDEX_EXCEPTIONS
            ):
                v = f"[Structure] Redundant index file: {rel_file.as_posix()}"
                violations.append(v)
                if is_high_signal(v, rel_file):
                    high_signal.append(v)

    print(f"\nScanned assets: {scanned}")
    print(f"Ignored assets (dir/file hits): {ignored_hits}")
    print(f"Total violations: {len(violations)}")
    print(f"High-signal violations: {len(high_signal)}")

    if high_signal:
        print("\n❌ High-signal hygiene violations:")
        for v in high_signal:
            print(f"  - {v}")
        return 1

    print("\n✅ High-signal hygiene audit passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(run_audit())
