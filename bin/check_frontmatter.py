#!/usr/bin/env python3
# ---
# domain: bin
# layer: tooling
# status: active
# ---
"""CI-ready frontmatter checker for B-OS Python modules.

Checks every .py file in organs/ and nucleus/ for a ``# ---`` comment-style
YAML frontmatter block at the top of the file (B-OS convention).

Usage:
    python3 bin/check_frontmatter.py                 # scan + report, exit 1 on violations
    python3 bin/check_frontmatter.py --report        # scan + print detailed report
    python3 bin/check_frontmatter.py --fix           # add minimal frontmatter to files missing it
    python3 bin/check_frontmatter.py --report --fix  # fix then report
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import click

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

SCAN_DIRS: list[str] = ["organs", "nucleus"]

EXCLUDE_DIRS: set[str] = {"__pycache__", ".venv", "venv", ".git", "node_modules"}

# Skip obvious test files (still report them as "skipped", not violations)
TEST_FILE_PREFIXES: tuple[str, ...] = ("test_",)
TEST_FILE_SUFFIXES: tuple[str, ...] = ("_test.py",)

# ---------------------------------------------------------------------------
# Frontmatter detection
# ---------------------------------------------------------------------------

_AUTO_MARKER = "AUTO_ADDED_METADATA"


def _first_lines(path: Path, n: int = 20) -> str:
    """Return first *n* lines of *path* as a single string."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
        return "\n".join(text.splitlines()[:n])
    except Exception:  # noqa: BLE001
        return ""


def has_comment_frontmatter(path: Path) -> bool:
    """Return True if file starts with ``# ---`` comment-block frontmatter (new B-OS standard)."""
    head = _first_lines(path, 10)
    for line in head.splitlines():
        stripped = line.strip()
        if stripped == "# ---":
            return True
        # Allow a shebang or blank line before the block
        if stripped and stripped not in ("#!/usr/bin/env python3", "#!/usr/bin/python3"):
            break
    return False


def has_docstring_frontmatter(path: Path) -> bool:
    """Return True if file has frontmatter inside a docstring (old/legacy style)."""
    head = _first_lines(path, 30)
    return "---" in head and '"""' in head[:200]


def has_any_frontmatter(path: Path) -> bool:
    """Return True if file has ANY recognized frontmatter style."""
    return has_comment_frontmatter(path) or has_docstring_frontmatter(path)


def has_auto_metadata(path: Path) -> bool:
    """Return True if file contains the AUTO_ADDED_METADATA constraint marker."""
    head = _first_lines(path, 30)
    return _AUTO_MARKER in head


def is_test_file(path: Path) -> bool:
    name = path.name
    return name.startswith(TEST_FILE_PREFIXES) or name.endswith(TEST_FILE_SUFFIXES)


def should_skip(path: Path) -> bool:
    """Return True if the file should be excluded from scanning."""
    for part in path.parts:
        if part in EXCLUDE_DIRS:
            return True
    return is_test_file(path)


# ---------------------------------------------------------------------------
# Scanner
# ---------------------------------------------------------------------------


class FileResult:
    __slots__ = ("path", "has_comment_fm", "has_docstring_fm", "has_auto")

    def __init__(self, path: Path, has_comment_fm: bool, has_docstring_fm: bool, has_auto: bool) -> None:
        self.path = path
        self.has_comment_fm = has_comment_fm
        self.has_docstring_fm = has_docstring_fm
        self.has_auto = has_auto

    @property
    def has_frontmatter(self) -> bool:
        return self.has_comment_fm or self.has_docstring_fm


def scan(dirs: list[str]) -> list[FileResult]:
    results: list[FileResult] = []
    for d in dirs:
        base = Path(d)
        if not base.exists():
            continue
        for f in sorted(base.rglob("*.py")):
            if should_skip(f):
                continue
            comment_fm = has_comment_frontmatter(f)
            docstring_fm = has_docstring_frontmatter(f)
            auto = has_auto_metadata(f)
            results.append(FileResult(f, comment_fm, docstring_fm, auto))
    return results


# ---------------------------------------------------------------------------
# Fix
# ---------------------------------------------------------------------------

_MINIMAL_FRONTMATTER_TEMPLATE = """\
# ---
# domain: {domain}
# layer: {layer}
# status: active
# ---
"""


def _infer_domain_layer(path: Path) -> tuple[str, str]:
    """Infer domain and layer from file path heuristics."""
    parts = path.parts
    # organs/D-Foo/... → domain: D-Foo, layer: organ
    if len(parts) >= 2 and parts[0] == "organs":
        domain = parts[1] if len(parts) > 1 else "unknown"
        return domain, "organ"
    # nucleus/... → domain: nucleus, layer: nucleus
    if parts[0] == "nucleus":
        return "nucleus", "nucleus"
    return "unknown", "module"


def fix_file(path: Path) -> None:
    """Prepend minimal ``# ---`` frontmatter to a file that is missing it."""
    domain, layer = _infer_domain_layer(path)
    header = _MINIMAL_FRONTMATTER_TEMPLATE.format(domain=domain, layer=layer)
    original = path.read_text(encoding="utf-8")
    path.write_text(header + original, encoding="utf-8")


# ---------------------------------------------------------------------------
# Report + CLI
# ---------------------------------------------------------------------------


def print_report(results: list[FileResult]) -> None:
    total = len(results)
    comment_fm = [r for r in results if r.has_comment_fm]
    docstring_fm = [r for r in results if r.has_docstring_fm and not r.has_comment_fm]
    auto_only = [r for r in results if r.has_auto]
    missing = [r for r in results if not r.has_frontmatter]

    click.echo(f"\nFrontmatter Audit: {total} files scanned")
    click.echo(f"  ✅ Proper # --- (comment-style) : {len(comment_fm)}")
    click.echo(f"  🔶 Legacy docstring-style        : {len(docstring_fm)}")
    click.echo(f"  ⚠️  AUTO_ADDED_METADATA flagged  : {len(auto_only)}")
    click.echo(f"  ❌ Truly missing frontmatter     : {len(missing)}")

    if missing:
        click.echo("\nFiles with NO frontmatter (must fix):")
        for r in missing:
            click.echo(f"  {r.path}")

    if auto_only:
        click.echo(f"\nFiles with AUTO_ADDED_METADATA (needs manual review, showing first 20 of {len(auto_only)}):")
        for r in auto_only[:20]:
            marker = "✅" if r.has_comment_fm else "🔶"
            click.echo(f"  {marker} {r.path}")
        if len(auto_only) > 20:
            click.echo(f"  ... and {len(auto_only) - 20} more")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check B-OS Python file frontmatter.")
    parser.add_argument("--report", action="store_true", help="Print detailed report")
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Add minimal # --- frontmatter to files missing it",
    )
    args = parser.parse_args(argv)

    results = scan(SCAN_DIRS)

    if args.fix:
        missing = [r for r in results if not r.has_frontmatter]
        for r in missing:
            fix_file(r.path)
            click.echo(f"  FIXED: {r.path}")
        # Re-scan after fixing
        results = scan(SCAN_DIRS)

    if args.report or not args.fix:
        print_report(results)

    missing_after = [r for r in results if not r.has_frontmatter]
    return 0 if not missing_after else 1


if __name__ == "__main__":
    sys.exit(main())
