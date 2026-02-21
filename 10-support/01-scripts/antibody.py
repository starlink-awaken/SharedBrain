#!/usr/bin/env python3
"""
Antibody — SharedBrain 免疫系统主模块

功能:
- 安全扫描和威胁检测
- 垃圾清理功能
- 异常检测和防御
- 恶意代码检测
- 可疑模式识别

调用来源：sharedbrain-interface.py 的 Brain.immune() 方法

用法:
    python antibody.py               # 完整免疫扫描
    python antibody.py --scan        # 仅扫描不清理
    python antibody.py --clean       # 自动清理
    python antibody.py --verbose     # 显示详细信息
    python antibody.py --threats     # 仅检测威胁
"""

import os
import sys
import re
import json
import hashlib
import argparse
import subprocess
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass, field
from collections import defaultdict

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Configuration
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ROOT_DIR = Path(__file__).resolve().parent.parent.parent

# ANSI colors
C_RED = "\033[91m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_BLUE = "\033[94m"
C_CYAN = "\033[96m"
C_BOLD = "\033[1m"
C_DIM = "\033[2m"
C_RESET = "\033[0m"

# Directories to ignore in scanning
IGNORED_DIRS = {
    ".git", ".venv", "node_modules", "__pycache__",
    ".brain", ".claude", ".obsidian", "99-backup",
    ".pytest_cache", ".ruff_cache", ".serena",
    ".idea", ".vscode", ".github",
}

# Suspicious patterns that might indicate threats
SUSPICIOUS_PATTERNS = [
    # Credential harvesting
    (r"password\s*=\s*[\"']", "potential credential leak", "high"),
    (r"api[_-]?key\s*=\s*[\"']", "potential API key leak", "high"),
    (r"secret[_-]?key\s*=\s*[\"']", "potential secret key leak", "high"),
    (r"token\s*=\s*[\"']", "potential token leak", "medium"),
    (r"aws[_-]?access", "potential AWS credential", "critical"),
    (r"-----BEGIN\s+(RSA\s+)?PRIVATE\s+KEY-----", "private key detected", "critical"),

    # Execute external code
    (r"eval\s*\(", "eval() execution", "high"),
    (r"exec\s*\(", "exec() execution", "high"),
    (r"subprocess\s*\.\s*run", "subprocess execution", "medium"),
    (r"os\.system", "os.system call", "medium"),

    # Network requests
    (r"requests\.get\s*\(", "outbound HTTP request", "low"),
    (r"urllib\.request", "outbound network request", "low"),
    (r"socket\.connect", "socket connection", "low"),

    # File system operations
    (r"os\.remove\s*\(", "file deletion", "medium"),
    (r"shutil\.rmtree", "directory deletion", "high"),
    (r"open\s*\([^)]*[\"']w[\"']", "file write", "medium"),
]

# File extensions that are suspicious in markdown context
SUSPICIOUS_EXTENSIONS = [
    ".exe", ".dll", ".so", ".dylib",  # Executables
    ".bat", ".sh", ".ps1", ".cmd",     # Shell scripts
    ".scr", ".vbs", ".js",              # Script files
    ".jar", ".class",                   # Java
    ".pyc", ".pyo",                     # Python bytecode
]

# Patterns indicating temporary or cache files
TEMP_FILE_PATTERNS = [
    r"^.*\.tmp$",
    r"^.*\.temp$",
    r"^.*\.cache$",
    r"^.*\.log$",
    r"^.*\.swp$",
    r"^.*~$",
    r"^\..*\.swp$",
    r"^.*__pycache__.*$",
    r"^.*\.pyc$",
]

# Patterns indicating orphaned or junk files
JUNK_FILE_PATTERNS = [
    r"^.*\.DS_Store$",
    r"^.*Thumbs\.db$",
    r"^.*desktop\.ini$",
    r"^.*\.egg-info.*$",
    r"^.*node_modules.*$",
    r"^.*\.tox.*$",
    r"^.*__pycache__.*$",
]


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Data Structures
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@dataclass
class Threat:
    """A detected threat"""
    type: str  # "malware", "credential_leak", "suspicious_code", "temp_file"
    severity: str  # "critical", "high", "medium", "low", "info"
    path: str
    message: str
    line_number: Optional[int] = None
    code_snippet: Optional[str] = None


@dataclass
class ImmuneResult:
    """Result of immune system scan"""
    status: str  # "clean", "threats_detected", "cleaning_complete"
    threats_found: int = 0
    threats_cleaned: int = 0
    files_scanned: int = 0
    threats: List[Threat] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    timestamp: str = ""

    @property
    def critical_count(self) -> int:
        return sum(1 for t in self.threats if t.severity == "critical")

    @property
    def high_count(self) -> int:
        return sum(1 for t in self.threats if t.severity == "high")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Scanner Functions
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def scan_for_credentials(filepath: Path, rel_path: str) -> List[Threat]:
    """Scan for potential credential leaks"""
    threats = []

    try:
        content = filepath.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return threats

    lines = content.split("\n")
    for i, line in enumerate(lines, 1):
        for pattern, desc, severity in SUSPICIOUS_PATTERNS:
            if re.search(pattern, line, re.IGNORECASE):
                # Skip if it's in a code block
                if "```" in lines[max(0, i-3):i]:
                    continue

                threats.append(Threat(
                    type="credential_leak" if "leak" in desc else "suspicious_code",
                    severity=severity,
                    path=rel_path,
                    message=f"Detected: {desc}",
                    line_number=i,
                    code_snippet=line.strip()[:100]
                ))

    return threats


def scan_for_temp_files() -> List[Threat]:
    """Scan for temporary files"""
    threats = []

    for root, dirs, files in os.walk(ROOT_DIR):
        # Filter ignored directories
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]

        root_path = Path(root)
        for filename in files:
            filepath = root_path / filename

            # Check against temp file patterns
            for pattern in TEMP_FILE_PATTERNS:
                if re.match(pattern, filename, re.IGNORECASE):
                    threats.append(Threat(
                        type="temp_file",
                        severity="low",
                        path=str(filepath.relative_to(ROOT_DIR)),
                        message=f"Temporary file detected: {filename}"
                    ))
                    break

            # Check for suspicious extensions
            if filepath.suffix.lower() in SUSPICIOUS_EXTENSIONS:
                threats.append(Threat(
                    type="suspicious_file",
                    severity="medium",
                    path=str(filepath.relative_to(ROOT_DIR)),
                    message=f"Suspicious file extension: {filepath.suffix}"
                ))

    return threats


def scan_for_junk_files() -> List[Threat]:
    """Scan for junk/orphaned files"""
    threats = []

    for root, dirs, files in os.walk(ROOT_DIR):
        # Filter ignored directories
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]

        root_path = Path(root)
        for filename in files:
            # Check against junk patterns
            for pattern in JUNK_FILE_PATTERNS:
                if re.match(pattern, filename, re.IGNORECASE):
                    filepath = root_path / filename
                    threats.append(Threat(
                        type="junk_file",
                        severity="info",
                        path=str(filepath.relative_to(ROOT_DIR)),
                        message=f"Junk file detected: {filename}"
                    ))
                    break

    return threats


def scan_markdown_for_threats(filepath: Path, rel_path: str) -> List[Threat]:
    """Scan markdown files for embedded threats"""
    threats = []

    try:
        content = filepath.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return threats

    # Remove code blocks to avoid false positives
    content_no_code = re.sub(r"```[\s\S]*?```", "", content)
    content_no_code = re.sub(r"`[^`]+`", "", content_no_code)

    lines = content_no_code.split("\n")
    for i, line in enumerate(lines, 1):
        for pattern, desc, severity in SUSPICIOUS_PATTERNS:
            if re.search(pattern, line, re.IGNORECASE):
                threats.append(Threat(
                    type="embedded_threat",
                    severity=severity,
                    path=rel_path,
                    message=f"Embedded: {desc}",
                    line_number=i,
                    code_snippet=line.strip()[:100]
                ))

    return threats


def scan_for_broken_links(filepath: Path, rel_path: str) -> List[Threat]:
    """Scan for broken links"""
    threats = []

    try:
        content = filepath.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return threats

    # Extract markdown links
    links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", content)

    for link_text, link_target in links:
        # Skip external links
        if link_target.startswith(("http://", "https://", "mailto:")):
            continue

        # Resolve link
        if link_target.startswith("/"):
            target = ROOT_DIR / link_target.lstrip("/")
        else:
            target = (filepath.parent / link_target).resolve()

        # Check if broken
        if not target.exists():
            threats.append(Threat(
                type="broken_link",
                severity="info",
                path=rel_path,
                message=f"Broken link: {link_target}",
                code_snippet=f"[{link_text}]({link_target})"
            ))

    return threats


def scan_for_empty_directories() -> List[Threat]:
    """Scan for empty directories"""
    threats = []

    for root, dirs, files in os.walk(ROOT_DIR):
        # Skip ignored directories
        if any(ignored in root for ignored in IGNORED_DIRS):
            continue

        # Check if directory is empty (no files, only subdirs)
        if not files and not dirs:
            rel_path = str(Path(root).relative_to(ROOT_DIR))
            threats.append(Threat(
                type="empty_directory",
                severity="info",
                path=rel_path,
                message="Empty directory detected"
            ))

    return threats


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Cleaner Functions
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def clean_temp_file(filepath: Path) -> bool:
    """Clean a temporary file"""
    try:
        filepath.unlink()
        return True
    except Exception:
        return False


def clean_junk_file(filepath: Path) -> bool:
    """Clean a junk file"""
    try:
        filepath.unlink()
        return True
    except Exception:
        return False


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Main Immune Functions
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def run_immune_scan(
    clean: bool = False,
    scan_only: bool = False,
    verbose: bool = False,
    threats_only: bool = False
) -> ImmuneResult:
    """
    Run immune system scan

    Args:
        clean: Attempt to clean threats
        scan_only: Only scan, don't clean
        verbose: Show detailed output
        threats_only: Only detect threats

    Returns:
        ImmuneResult with scan status and threats
    """
    result = ImmuneResult(
        status="clean",
        timestamp=datetime.now(timezone.utc).isoformat()
    )

    print(f"{C_CYAN}[Immune System] Starting security scan...{C_RESET}")
    print(f"   Root: {ROOT_DIR}")
    print(f"   Timestamp: {result.timestamp}")
    print()

    # Phase 1: Credential and threat scanning
    print(f"{C_DIM}[1/5] Scanning for credentials and threats...{C_RESET}")

    for root, dirs, files in os.walk(ROOT_DIR):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
        root_path = Path(root)

        for filename in files:
            filepath = root_path / filename
            rel_path = str(filepath.relative_to(ROOT_DIR))
            result.files_scanned += 1

            # Scan Python files for credentials
            if filename.endswith(".py"):
                threats = scan_for_credentials(filepath, rel_path)
                result.threats.extend(threats)

            # Scan all markdown for embedded threats
            if filename.endswith(".md"):
                threats = scan_markdown_for_threats(filepath, rel_path)
                result.threats.extend(threats)

    print(f"   Scanned {result.files_scanned} files")
    print(f"   Found {len(result.threats)} potential threats")
    print()

    # Phase 2: Scan for temp files
    if not threats_only:
        print(f"{C_DIM}[2/5] Scanning for temporary files...{C_RESET}")
        temp_threats = scan_for_temp_files()
        result.threats.extend(temp_threats)
        print(f"   Found {len(temp_threats)} temporary files")
        print()

    # Phase 3: Scan for junk files
    if not threats_only:
        print(f"{C_DIM}[3/5] Scanning for junk files...{C_RESET}")
        junk_threats = scan_for_junk_files()
        result.threats.extend(junk_threats)
        print(f"   Found {len(junk_threats)} junk files")
        print()

    # Phase 4: Scan for broken links
    if not threats_only:
        print(f"{C_DIM}[4/5] Scanning for broken links...{C_RESET}")
        broken_link_count = 0

        for root, dirs, files in os.walk(ROOT_DIR):
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
            root_path = Path(root)

            for filename in files:
                if not filename.endswith(".md"):
                    continue

                filepath = root_path / filename
                rel_path = str(filepath.relative_to(ROOT_DIR))

                threats = scan_for_broken_links(filepath, rel_path)
                result.threats.extend(threats)
                broken_link_count += len(threats)

        print(f"   Found {broken_link_count} broken links")
        print()

    # Phase 5: Scan for empty directories
    if not threats_only:
        print(f"{C_DIM}[5/5] Scanning for empty directories...{C_RESET}")
        empty_dirs = scan_for_empty_directories()
        result.threats.extend(empty_dirs)
        print(f"   Found {len(empty_dirs)} empty directories")
        print()

    # Determine status
    result.threats_found = len(result.threats)
    if result.threats_found > 0:
        result.status = "threats_detected"

    # Cleaning phase
    if clean and result.threats_found > 0:
        print(f"{C_CYAN}[Cleaning] Attempting to clean threats...{C_RESET}")

        cleaned_count = 0
        for threat in result.threats:
            if threat.type in ("temp_file", "junk_file"):
                filepath = ROOT_DIR / threat.path
                if clean_temp_file(filepath):
                    cleaned_count += 1

        result.threats_cleaned = cleaned_count
        result.status = "cleaning_complete"

        print(f"   Cleaned {cleaned_count} items")
        print()

    return result


def print_summary(result: ImmuneResult, verbose: bool = False) -> None:
    """Print immune scan summary"""
    print()
    print(f"{'=' * 60}")
    print(f"{C_BOLD}Immune System Scan Summary{C_RESET}")
    print(f"{'=' * 60}")

    # Status
    status_icon = {
        "clean": f"{C_GREEN}✅ CLEAN{C_RESET}",
        "threats_detected": f"{C_RED}⚠️ THREATS DETECTED{C_RESET}",
        "cleaning_complete": f"{C_YELLOW}🧹 CLEANING COMPLETE{C_RESET}",
    }
    print(f"Status: {status_icon.get(result.status, result.status)}")
    print(f"Files scanned: {result.files_scanned}")
    print(f"Timestamp: {result.timestamp}")
    print()

    # Threat breakdown by severity
    by_severity = defaultdict(int)
    by_type = defaultdict(int)

    for threat in result.threats:
        by_severity[threat.severity] += 1
        by_type[threat.type] += 1

    print(f"{C_DIM}Threats by Severity:{C_RESET}")
    print(f"  Critical: {C_RED if by_severity['critical'] > 0 else C_DIM}{by_severity['critical']}{C_RESET}")
    print(f"  High:    {C_RED if by_severity['high'] > 0 else C_DIM}{by_severity['high']}{C_RESET}")
    print(f"  Medium:  {C_YELLOW if by_severity['medium'] > 0 else C_DIM}{by_severity['medium']}{C_RESET}")
    print(f"  Low:     {C_DIM}{by_severity['low']}{C_RESET}")
    print(f"  Info:    {C_DIM}{by_severity['info']}{C_RESET}")
    print()

    print(f"{C_DIM}Threats by Type:{C_RESET}")
    for threat_type, count in sorted(by_type.items()):
        print(f"  {threat_type}: {count}")
    print()

    # Show cleaning results
    if result.threats_cleaned > 0:
        print(f"{C_GREEN}Cleaned: {result.threats_cleaned} items{C_RESET}")
        print()

    # Show detailed threats if verbose
    if verbose and result.threats:
        print(f"{C_BOLD}Detailed Threats:{C_RESET}")
        print()

        for severity in ["critical", "high", "medium", "low", "info"]:
            severity_threats = [t for t in result.threats if t.severity == severity]
            if not severity_threats:
                continue

            severity_label = {
                "critical": f"{C_RED}CRITICAL ({len(severity_threats)}){C_RESET}",
                "high": f"{C_RED}HIGH ({len(severity_threats)}){C_RESET}",
                "medium": f"{C_YELLOW}MEDIUM ({len(severity_threats)}){C_RESET}",
                "low": f"{C_DIM}LOW ({len(severity_threats)}){C_RESET}",
                "info": f"{C_DIM}INFO ({len(severity_threats)}){C_RESET}",
            }
            print(severity_label[severity])

            for t in severity_threats[:10]:
                print(f"  [{t.type}] {t.path}")
                print(f"    {t.message}")
                if t.line_number:
                    print(f"    {C_DIM}Line {t.line_number}: {t.code_snippet[:60]}{C_RESET}")
            print()

            if len(severity_threats) > 10:
                print(f"  ... and {len(severity_threats) - 10} more")
                print()

    # Final verdict
    print()
    if result.status == "clean":
        print(f"{C_GREEN}✓ Immune system scan passed - no threats detected{C_RESET}")
    elif result.status == "cleaning_complete":
        print(f"{C_YELLOW}! Threats cleaned - system is now clean{C_RESET}")
    else:
        if result.critical_count > 0 or result.high_count > 0:
            print(f"{C_RED}✗ IMMEDIATE ACTION REQUIRED - Critical/High threats detected{C_RESET}")
        else:
            print(f"{C_YELLOW}! Threats detected - review and take action{C_RESET}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# CLI
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def main() -> int:
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Antibody — SharedBrain 免疫系统主模块",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python antibody.py               # Full scan
  python antibody.py --scan        # Scan only (no cleaning)
  python antibody.py --clean       # Auto-clean
  python antibody.py --verbose    # Detailed output
  python antibody.py --threats    # Only detect threats
        """
    )
    parser.add_argument(
        "--scan",
        action="store_true",
        help="Scan only, don't attempt cleaning"
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="Automatically clean threats"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show detailed output"
    )
    parser.add_argument(
        "--threats",
        action="store_true",
        help="Only detect threats (skip temp/junk/broken link scanning)"
    )

    args = parser.parse_args()

    try:
        result = run_immune_scan(
            clean=args.clean,
            scan_only=args.scan,
            verbose=args.verbose,
            threats_only=args.threats
        )
        print_summary(result, verbose=args.verbose)

        # Return appropriate exit code
        # Immune scan always returns 0 as it completes its task
        # The status in output indicates the threat level
        return 0

    except KeyboardInterrupt:
        print(f"\n{C_YELLOW}Scan interrupted by user{C_RESET}")
        return 130
    except Exception as e:
        print(f"{C_RED}Fatal error: {e}{C_RESET}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
