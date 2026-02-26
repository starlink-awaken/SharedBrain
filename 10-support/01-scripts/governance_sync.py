#!/usr/bin/env python3
"""
Governance Sync — SharedBrain 治理数据同步模块

功能:
- 与 Git 仓库同步治理文件
- 同步 04-governance/ 层的内容
- 验证治理文件完整性
- 返回同步结果状态

调用来源：sharedbrain-interface.py 的 Brain.sync() 方法

用法:
    python governance_sync.py              # 完整同步
    python governance_sync.py --dry-run    # 仅显示将要同步的内容
    python governance_sync.py --verbose    # 显示详细信息
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Configuration
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
try:
    import sys as _sys_gs
    if str(ROOT_DIR) not in _sys_gs.path:
        _sys_gs.path.insert(0, str(ROOT_DIR))
    from lib.paths import GOVERNANCE_DIR, ROOT_DIR  # noqa: E402, F811
except ImportError:
    GOVERNANCE_DIR = ROOT_DIR / "04-governance"
SYNC_STATE_FILE = ROOT_DIR / ".brain" / "governance_sync_state.json"

# ANSI colors
C_RED = "\033[91m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_BLUE = "\033[94m"
C_CYAN = "\033[96m"
C_BOLD = "\033[1m"
C_DIM = "\033[2m"
C_RESET = "\033[0m"

# Governance subdirectories
GOVERNANCE_SUBDIRS = [
    "01-constitution",
    "02-standards",
    "03-protocols",
    "04-sops",
]


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Data Structures
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@dataclass
class SyncResult:
    """Sync operation result"""
    status: str  # "success", "partial", "failed"
    files_synced: int
    files_skipped: int
    files_failed: int
    new_files: int
    modified_files: int
    deleted_files: int
    warnings: list[str]
    errors: list[str]
    timestamp: str


@dataclass
class FileState:
    """Track individual file state"""
    path: str
    hash: str
    size: int
    mtime: float
    synced_at: str


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Helper Functions
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def compute_file_hash(filepath: Path) -> str:
    """Compute SHA256 hash of a file"""
    hasher = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hasher.update(chunk)
        return hasher.hexdigest()[:16]
    except Exception as e:
        return f"error:{e}"


def get_git_status() -> dict[str, str]:
    """Get git repository status"""
    try:
        result = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=ROOT_DIR,
            capture_output=True,
            text=True,
            timeout=30
        )
        changes = {}
        for line in result.stdout.splitlines():
            if line.strip():
                status = line[:3].strip()
                path = line[3:].strip()
                changes[path] = status
        return changes
    except Exception as e:
        return {"error": str(e)}


def get_git_branch() -> str:
    """Get current git branch"""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=ROOT_DIR,
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.stdout.strip()
    except Exception:
        return "unknown"


def get_git_commit() -> str:
    """Get current git commit hash"""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=ROOT_DIR,
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.stdout.strip()
    except Exception:
        return "unknown"


def load_sync_state() -> dict[str, FileState]:
    """Load previous sync state"""
    if not SYNC_STATE_FILE.exists():
        return {}

    try:
        with open(SYNC_STATE_FILE, encoding="utf-8") as f:
            data = json.load(f)

        return {
            path: FileState(**state)
            for path, state in data.get("files", {}).items()
        }
    except Exception:
        return {}


def save_sync_state(state: dict[str, FileState], result: SyncResult) -> bool:
    """Save sync state"""
    try:
        SYNC_STATE_FILE.parent.mkdir(exist_ok=True)
        data = {
            "last_sync": result.timestamp,
            "files": {path: asdict(state) for path, state in state.items()}
        }
        with open(SYNC_STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception:
        return False


def scan_governance_files() -> list[Path]:
    """Scan all governance files"""
    files = []

    if not GOVERNANCE_DIR.exists():
        return files

    for subdir in GOVERNANCE_SUBDIRS:
        subpath = GOVERNANCE_DIR / subdir
        if subpath.exists() and subpath.is_dir():
            for root, _, filenames in os.walk(subpath):
                for filename in filenames:
                    if filename.endswith(".md"):
                        files.append(Path(root) / filename)

    # Also include root level governance files
    for filepath in GOVERNANCE_DIR.glob("*.md"):
        if filepath.is_file():
            files.append(filepath)

    return sorted(files)


def validate_frontmatter(filepath: Path) -> tuple[bool, list[str]]:
    """Validate markdown file frontmatter"""
    errors = []

    try:
        content = filepath.read_text(encoding="utf-8")
    except Exception as e:
        return False, [f"Cannot read file: {e}"]

    if not content.startswith("---"):
        errors.append("Missing frontmatter (must start with ---)")
        return False, errors

    # Extract frontmatter
    parts = content.split("---", 2)
    if len(parts) < 3:
        errors.append("Invalid frontmatter (missing closing ---)")
        return False, errors

    frontmatter = parts[1]

    # Check required fields
    required_fields = ["Status:", "Version:", "Owner:", "Created:", "Layer:", "Type:"]
    for field in required_fields:
        if field not in frontmatter:
            errors.append(f"Missing required field: {field}")

    # Validate Layer field
    if "Layer:" in frontmatter:
        for line in frontmatter.split("\n"):
            if line.startswith("Layer:"):
                layer = line.split(":", 1)[1].strip()
                if layer not in ["L-2", "L-1", "L0", "L1", "L2", "L3", "L4"]:
                    errors.append(f"Invalid Layer value: {layer}")
                break

    # Validate Status field
    if "Status:" in frontmatter:
        for line in frontmatter.split("\n"):
            if line.startswith("Status:"):
                status = line.split(":", 1)[1].strip()
                if status not in ["ACTIVE", "DRAFT", "ARCHIVED", "DEPRECATED"]:
                    errors.append(f"Invalid Status value: {status}")
                break

    return len(errors) == 0, errors


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Core Functions
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def run_sync(dry_run: bool = False, verbose: bool = False) -> SyncResult:
    """
    Run governance sync operation

    Args:
        dry_run: If True, only show what would be synced
        verbose: If True, show detailed output

    Returns:
        SyncResult with sync status and details
    """
    timestamp = datetime.now(timezone.utc).isoformat()
    result = SyncResult(
        status="success",
        files_synced=0,
        files_skipped=0,
        files_failed=0,
        new_files=0,
        modified_files=0,
        deleted_files=0,
        warnings=[],
        errors=[],
        timestamp=timestamp
    )

    print(f"{C_CYAN}[Governance Sync] Starting sync...{C_RESET}")
    print(f"   Target: {GOVERNANCE_DIR}")
    print(f"   Timestamp: {timestamp}")
    print()

    # 1. Check git status
    print(f"{C_DIM}[1/4] Checking Git status...{C_RESET}")
    git_status = get_git_status()
    branch = get_git_branch()
    commit = get_git_commit()
    print(f"   Branch: {C_BOLD}{branch}{C_RESET}")
    print(f"   Commit: {C_DIM}{commit}{C_RESET}")

    if "error" in git_status:
        result.warnings.append(f"Git status unavailable: {git_status['error']}")
    else:
        changed_files = [p for p in git_status if p.startswith("04-governance/")]
        if changed_files:
            print(f"   Changed governance files: {len(changed_files)}")
            if verbose:
                for path, status in git_status.items():
                    if path.startswith("04-governance/"):
                        print(f"     [{status}] {path}")
    print()

    # 2. Load previous sync state
    print(f"{C_DIM}[2/4] Loading sync state...{C_RESET}")
    old_state = load_sync_state()
    print(f"   Previous sync: {len(old_state)} files tracked")
    print()

    # 3. Scan governance files
    print(f"{C_DIM}[3/4] Scanning governance files...{C_RESET}")
    files = scan_governance_files()
    print(f"   Found {len(files)} governance files")

    if dry_run:
        print(f"   {C_YELLOW}[DRY RUN] Would sync {len(files)} files{C_RESET}")

    # 4. Sync each file
    print(f"{C_DIM}[4/4] Syncing files...{C_RESET}")
    new_state: dict[str, FileState] = {}

    # Track old paths for deletion detection
    old_paths = set(old_state.keys())

    for filepath in files:
        rel_path = str(filepath.relative_to(ROOT_DIR))
        old_paths.discard(rel_path)

        if dry_run:
            result.files_skipped += 1
            continue

        try:
            # Compute current state
            file_hash = compute_file_hash(filepath)
            stat = filepath.stat()

            # Check if file changed
            old_file_state = old_state.get(rel_path)

            if old_file_state is None:
                # New file
                result.new_files += 1
                if verbose:
                    print(f"   {C_GREEN}[NEW]{C_RESET} {rel_path}")
            elif old_file_state.hash != file_hash:
                # Modified file
                result.modified_files += 1
                if verbose:
                    print(f"   {C_BLUE}[MOD]{C_RESET} {rel_path}")
            else:
                # Unchanged
                result.files_skipped += 1
                if verbose:
                    print(f"   {C_DIM}[---]{C_RESET} {rel_path}")
                new_state[rel_path] = old_file_state
                continue

            # Validate frontmatter
            is_valid, fm_errors = validate_frontmatter(filepath)
            if not is_valid:
                result.warnings.append(f"{rel_path}: {'; '.join(fm_errors)}")

            # Update state
            new_state[rel_path] = FileState(
                path=rel_path,
                hash=file_hash,
                size=stat.st_size,
                mtime=stat.st_mtime,
                synced_at=timestamp
            )
            result.files_synced += 1

        except Exception as e:
            result.files_failed += 1
            result.errors.append(f"{rel_path}: {e}")

    # Detect deleted files
    for old_path in old_paths:
        if old_path.startswith("04-governance/"):
            result.deleted_files += 1
            if verbose:
                print(f"   {C_RED}[DEL]{C_RESET} {old_path}")

    # Save new state
    if not dry_run:
        save_sync_state(new_state, result)

    # Determine overall status
    if result.files_failed > 0:
        result.status = "partial"
    if result.files_failed > len(files) * 0.1:  # More than 10% failures
        result.status = "failed"

    return result


def print_summary(result: SyncResult, verbose: bool = False) -> None:
    """Print sync summary"""
    print()
    print(f"{'=' * 60}")
    print(f"{C_BOLD}Governance Sync Summary{C_RESET}")
    print(f"{'=' * 60}")

    # Status
    status_icon = {
        "success": f"{C_GREEN}✅ SUCCESS{C_RESET}",
        "partial": f"{C_YELLOW}⚠️ PARTIAL{C_RESET}",
        "failed": f"{C_RED}❌ FAILED{C_RESET}",
    }
    print(f"Status: {status_icon.get(result.status, result.status)}")
    print(f"Timestamp: {result.timestamp}")
    print()

    # Stats
    print(f"{C_DIM}Statistics:{C_RESET}")
    print(f"  Files synced:     {C_BOLD}{result.files_synced}{C_RESET}")
    print(f"  Files skipped:    {C_DIM}{result.files_skipped}{C_RESET}")
    print(f"  Files failed:     {C_RED if result.files_failed > 0 else C_DIM}{result.files_failed}{C_RESET}")
    print()
    print(f"  New files:        {C_GREEN}+{result.new_files}{C_RESET}")
    print(f"  Modified files:   {C_BLUE}~{result.modified_files}{C_RESET}")
    print(f"  Deleted files:    {C_RED}-{result.deleted_files}{C_RESET}")
    print()

    # Warnings
    if result.warnings:
        print(f"{C_YELLOW}Warnings ({len(result.warnings)}):{C_RESET}")
        for w in result.warnings[:10]:
            print(f"  - {w}")
        if len(result.warnings) > 10:
            print(f"  ... and {len(result.warnings) - 10} more")
        print()

    # Errors
    if result.errors:
        print(f"{C_RED}Errors ({len(result.errors)}):{C_RESET}")
        for e in result.errors[:10]:
            print(f"  - {e}")
        if len(result.errors) > 10:
            print(f"  ... and {len(result.errors) - 10} more")
        print()

    # Return code hint
    if result.status == "success":
        print(f"{C_GREEN}✓ Governance sync completed successfully{C_RESET}")
    elif result.status == "partial":
        print(f"{C_YELLOW}! Governance sync completed with warnings{C_RESET}")
    else:
        print(f"{C_RED}✗ Governance sync failed{C_RESET}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# CLI
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def main() -> int:
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Governance Sync — SharedBrain 治理数据同步模块",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python governance_sync.py              # Full sync
  python governance_sync.py --dry-run    # Preview only
  python governance_sync.py --verbose    # Detailed output
        """
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be synced without making changes"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show detailed output"
    )

    args = parser.parse_args()

    try:
        result = run_sync(dry_run=args.dry_run, verbose=args.verbose)
        print_summary(result, verbose=args.verbose)

        # Return appropriate exit code
        if result.status == "failed":
            return 1
        return 0

    except KeyboardInterrupt:
        print(f"\n{C_YELLOW}Sync interrupted by user{C_RESET}")
        return 130
    except Exception as e:
        print(f"{C_RED}Fatal error: {e}{C_RESET}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
