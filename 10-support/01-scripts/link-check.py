#!/usr/bin/env python3
import argparse
import os
import re
from fnmatch import fnmatch
from pathlib import Path

import yaml

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
ROOT = Path(".").resolve()
LAYEMAP_PATH = ROOT / ".layermap.yaml"
DEFAULT_IGNORES = {
    ".git",
    ".venv",
    "node_modules",
    "99-backup",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".idea",
    ".brain",
    ".claude",
    ".obsidian",
    ".spec-workflow",
}


def load_ignored_patterns() -> list[str]:
    patterns = []
    if LAYEMAP_PATH.exists():
        try:
            data = yaml.safe_load(LAYEMAP_PATH.read_text(encoding="utf-8")) or {}
            patterns.extend((data.get("exceptions", {}) or {}).get("ignored", []) or [])
        except Exception:
            pass
    return patterns


def should_ignore(rel_path: Path, ignored_patterns: list[str]) -> bool:
    parts = set(rel_path.parts)
    if parts & DEFAULT_IGNORES:
        return True
    rel = rel_path.as_posix()
    for pattern in ignored_patterns:
        if fnmatch(rel, pattern):
            return True
    return False


def classify(rel_path: Path) -> str:
    rel = rel_path.as_posix()
    if rel.startswith("06-context/30-areas/rfc/active/"):
        return "active"
    if "/archive/" in rel or rel.startswith("09-output/02-archive/"):
        return "archive"
    if rel.startswith("99-backup/"):
        return "backup"
    return "other"


def iter_md_files(scope: str, ignored_patterns: list[str]):
    for p in ROOT.rglob("*.md"):
        rel = p.relative_to(ROOT)
        bucket = classify(rel)
        if scope != "all" and bucket != scope:
            continue
        if should_ignore(rel, ignored_patterns):
            continue
        yield p, rel, bucket


def is_placeholder_link(link: str) -> bool:
    markers = ["Path/To", "example", "示例", "相对路径", "your-"]
    return any(m in link for m in markers)


def check_links(scope: str = "all"):
    ignored_patterns = load_ignored_patterns()
    total = 0
    broken = []
    by_bucket = {"active": 0, "archive": 0, "backup": 0, "other": 0}

    for abs_path, rel_path, bucket in iter_md_files(scope, ignored_patterns):
        text = abs_path.read_text(encoding="utf-8", errors="ignore")
        for target in LINK_RE.findall(text):
            link = target.strip()
            if not link or link.startswith(("http://", "https://", "mailto:", "#")):
                continue
            if is_placeholder_link(link):
                continue

            total += 1
            normalized = link.split("#", 1)[0].split("?", 1)[0].strip()
            if not normalized:
                continue

            if normalized.startswith("/"):
                candidate = ROOT / normalized.lstrip("/")
            else:
                candidate = abs_path.parent / normalized

            if not candidate.exists():
                by_bucket[bucket] += 1
                broken.append({
                    "bucket": bucket,
                    "source": rel_path.as_posix(),
                    "target": link,
                })

    return total, by_bucket, broken


def main():
    parser = argparse.ArgumentParser(description="SharedBrain link checker with stratified output")
    parser.add_argument("--scope", choices=["all", "active", "archive", "backup", "other"], default="all")
    parser.add_argument("--top", type=int, default=20)
    args = parser.parse_args()

    total, by_bucket, broken = check_links(scope=args.scope)

    print(f"Scope: {args.scope}")
    print(f"Total internal links checked: {total}")
    print(f"Broken links found: {len(broken)}")
    print("Broken by bucket:")
    print(f"- active: {by_bucket['active']}")
    print(f"- archive: {by_bucket['archive']}")
    print(f"- backup: {by_bucket['backup']}")
    print(f"- other: {by_bucket['other']}")

    if broken:
        print("\nTop broken links:")
        for b in broken[: args.top]:
            print(f"- [{b['bucket']}] {b['source']} -> {b['target']}")

    if args.scope == "active" and by_bucket["active"] > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
