import argparse
import logging
import os
import re
import sys
from pathlib import Path
from typing import Any

import yaml

# Optional: GovernanceRegistry integration (Phase 2)
try:
    import sys as _sys
    _sys.path.insert(0, str(Path(__file__).parent))
    from lib.governance_core import get_registry as _get_registry
    _REGISTRY_AVAILABLE = True
except ImportError:
    _REGISTRY_AVAILABLE = False

# Import unified configuration
try:
    from config import get_governance_config
    GOVERNANCE_CONFIG = get_governance_config()
except ImportError:
    # Fallback for standalone execution
    import yaml
    CONFIG_FILE = Path(__file__).parent / "config.yaml"
    try:
        with open(CONFIG_FILE) as f:
            GOVERNANCE_CONFIG = yaml.safe_load(f).get('governance', {})
    except Exception:
        GOVERNANCE_CONFIG = {}

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Extract meta-mechanism enforcement date from config
META_MECHANISM_ENFORCEMENT_DATE_STR = GOVERNANCE_CONFIG.get(
    'meta_mechanism_enforcement_date',
    '2026-02-16'  # Default fallback
)

# Parse enforcement date
try:
    META_MECHANISM_ENFORCEMENT_DATE = tuple(
        int(x) for x in META_MECHANISM_ENFORCEMENT_DATE_STR.split('-')
    )
except (ValueError, AttributeError):
    logger.error(
        f"Invalid date format in config: {META_MECHANISM_ENFORCEMENT_DATE_STR}. "
        "Using default: 2026-02-16"
    )
    META_MECHANISM_ENFORCEMENT_DATE = (2026, 2, 16)


def read_file_content(filepath: str) -> str | None:
    """Read file content with proper error handling.

    Args:
        filepath: Path to the file to read

    Returns:
        str or None: File content, or None if read failed
    """
    try:
        with open(filepath, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        logger.warning(f"File not found: {filepath}")
        return None
    except PermissionError:
        logger.error(f"Permission denied reading file: {filepath}")
        return None
    except UnicodeDecodeError as e:
        logger.error(f"Encoding error in {filepath}: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error reading {filepath}: {e}")
        return None


# Key name normalization mapping (Chinese -> English)
KEY_NORMALIZATION = {
    # Standard keys
    "层级": "Layer",
    "类型": "Type",
    "版本": "Version",
    "创建": "Created",
    "创建日期": "Created",
    "更新": "Updated",
    "状态": "Status",
    "授权": "Authority",
    "负责": "Owner",
    "执行协议": "Protocol",
    "生成器": "Generator",
    "锚定者": "Anchor",
    # Task-specific keys
    "任务 ID": "TaskID",
    "任务名称": "TaskName",
    "主执行者": "Owner",
    "协调者": "Coordinator",
    "审查者": "Reviewer",
    "预计工时": "EstimatedHours",
    "优先级": "Priority",
}

def parse_metadata(content: str) -> dict[str, str]:
    """Parse metadata from document content.

    Args:
        content: Document content string

    Returns:
        Dictionary of metadata key-value pairs
    """
    metadata: dict[str, str] = {}
    lines = content.split("\n")
    for line in lines[:20]:
        # Remove blockquote prefix if present
        clean_line = line.strip()
        if clean_line.startswith("> "):
            clean_line = clean_line[2:]

        # Match **key**: value format (supports spaces in key)
        match = re.match(r"\*\*([^\*]+)\*\*:\s*(.+)", clean_line)
        if match:
            key = match.group(1).strip()
            value = match.group(2).strip()
            # Normalize key names
            key = KEY_NORMALIZATION.get(key, key)
            metadata[key] = value
        else:
            # Match key: value format (supports spaces and Chinese)
            match_loose = re.match(r"([^:]+):\s*(.+)", clean_line)
            if match_loose and not clean_line.startswith("-"):
                key = match_loose.group(1).strip()
                value = match_loose.group(2).strip()
                # Normalize key names
                key = KEY_NORMALIZATION.get(key, key)
                metadata[key] = value
    return metadata


def parse_contract_rules(contract_path: str) -> list[dict[str, Any]]:
    """Parse contract rules from a contract file.

    Args:
        contract_path: Path to the contract file

    Returns:
        List of rule dictionaries
    """
    rules: list[dict[str, Any]] = []
    content = read_file_content(contract_path)
    if not content:
        return rules

    section_match = re.search(
        r"(?:Content Structure|内容结构)([\s\S]+?)(?:##|$)", content, re.IGNORECASE
    )
    if section_match:
        section_content = section_match.group(1)
        matches = re.finditer(r"-\s*\*\*([^\*]+)\*\*", section_content)
        for match in matches:
            raw_keyword = match.group(1)

            clean_keyword = raw_keyword.replace("（", "(").replace("）", ")")

            main_keyword = clean_keyword.split("(")[0].strip()
            aliases = [main_keyword]

            if "(" in clean_keyword:
                alias_part = clean_keyword.split("(")[1].strip(")")
                parts = re.split(r"[,，\s]+(?:or|或)?[\s]*", alias_part)
                aliases.extend([p.strip() for p in parts if p.strip()])

            rules.append(
                {"type": "section_check", "keywords": aliases, "raw": match.group(0)}
            )

    return rules


REQUIRED_KEYS = {
    "Status",
    "Version",
    "Owner",
    "Authority"
}

META_MECHANISM_REFERENCES: list[str] = [
    "06-context/30-areas/rfc/active/rfc--discussion-to-protocol-mechanism--20260216.md",
    "06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md",
]


def parse_date(value: str | None) -> tuple[int, int, int] | None:
    """Parse date string to tuple.

    Args:
        value: Date string in format YYYY-MM-DD

    Returns:
        Tuple of (year, month, day) or None if parsing fails
    """
    if not value:
        return None
    match = re.match(r"(\d{4})-(\d{2})-(\d{2})", value.strip("'\" "))
    if not match:
        return None
    return tuple(int(x) for x in match.groups())


def requires_meta_mechanism(metadata: dict[str, str], filepath: str) -> bool:
    """Check if a document requires meta-mechanism reference.

    Documents of type RFC/Protocol/Governance/Standard created on or after
    the enforcement date require meta-mechanism references.

    Args:
        metadata: Document metadata dictionary
        filepath: Path to the document

    Returns:
        bool: True if meta-mechanism reference is required
    """
    type_value = str(metadata.get("Type", "")).lower()
    if not type_value:
        return False
    is_target_type = any(
        key in type_value for key in ["rfc", "protocol", "governance", "standard"]
    )
    if not is_target_type:
        return False
    created = parse_date(metadata.get("Created"))
    if not created:
        return False
    return created >= META_MECHANISM_ENFORCEMENT_DATE


def has_meta_mechanism_reference(content):
    if "未适用元机制族" in content:
        return True
    return any(ref in content for ref in META_MECHANISM_REFERENCES)

def check_file_compliance(filepath, rules):
    errors = []
    content = read_file_content(filepath)
    if not content:
        return ["Unable to read file"]

    metadata = parse_metadata(content)
    if not metadata:
        errors.append("Missing Metadata Block")
    else:
        # Check for required keys
        normalized_keys = set(metadata.keys())
        missing_keys = [key for key in REQUIRED_KEYS if key not in normalized_keys]
        if missing_keys:
             errors.append(f"Missing required metadata keys: {', '.join(missing_keys)}")

    for rule in rules:
        if rule["type"] == "section_check":
            keywords = rule["keywords"]
            found = False

            for kw in keywords:
                pattern = rf"(?:#{{1,6}}|\*\*)\s*(?:[\d\.]+\s*)?{re.escape(kw)}"

                if re.search(pattern, content, re.IGNORECASE):
                    found = True
                    break

            if not found:
                errors.append(
                    f"Missing required section: {keywords[0]} (or aliases: {', '.join(keywords[1:])})"
                )

    if metadata and requires_meta_mechanism(metadata, filepath):
        if not has_meta_mechanism_reference(content):
            errors.append("Missing meta-mechanism reference (DTPM or EGMP Meta-Mechanisms)")

    return errors


def check_frontmatter(filepath, content):
    errors = []
    lines = content.split("\n")

    has_frontmatter = (
        len(lines) > 2 and lines[0].strip() == "---" and lines[1].strip() != "---"
    )

    frontmatter_end = -1
    if has_frontmatter:
        for i, line in enumerate(lines[1:], 1):
            if line.strip() == "---":
                frontmatter_end = i
                break

    if has_frontmatter and frontmatter_end > 0:
        metadata_area = lines[frontmatter_end : min(frontmatter_end + 15, len(lines))]
        for line in metadata_area:
            if re.match(r"\*\*[A-Za-z]+\*\*:", line):
                errors.append(
                    "Frontmatter混用: 同时使用frontmatter和标准格式 **Key**: Value"
                )
                break

    return errors


def _derive_authority(filepath: str) -> str:
    """Derive the authority string from a filepath.

    Looks for the top-level pillar directory (e.g. 04-governance) and returns
    ``<pillar>/INDEX.md``.

    Args:
        filepath: Absolute or relative path to the file.

    Returns:
        Authority string such as ``04-governance/INDEX.md``.
    """
    parts = filepath.replace("\\", "/").split("/")
    pillar_pattern = re.compile(r"^\d{2}-")
    for part in parts:
        if pillar_pattern.match(part):
            return f"{part}/INDEX.md"
    # Fallback: use the first non-root directory segment
    return "INDEX.md"


def _fix_missing_authority(filepath: str, content: str) -> str:
    """Insert an Authority field into the document metadata.

    Handles both YAML frontmatter (``---`` fences) and inline
    ``**Key**: Value`` style metadata.

    Args:
        filepath: Path used to derive the authority value.
        content: Current file content.

    Returns:
        Updated content string.
    """
    authority_value = _derive_authority(filepath)
    lines = content.split("\n")

    # ── YAML frontmatter path ────────────────────────────────────────────────
    if len(lines) > 1 and lines[0].strip() == "---":
        end_idx = -1
        for i, line in enumerate(lines[1:], 1):
            if line.strip() == "---":
                end_idx = i
                break
        if end_idx > 0:
            # Only insert if not already present
            frontmatter_block = "\n".join(lines[1:end_idx])
            if not re.search(r"(?i)^authority\s*:", frontmatter_block, re.MULTILINE):
                lines.insert(end_idx, f"Authority: {authority_value}")
            return "\n".join(lines)

    # ── Inline **Key**: Value path ────────────────────────────────────────────
    # Already present?
    if re.search(r"\*\*Authority\*\*:", content):
        return content

    # Find the **Owner**: line within the first 30 lines and insert after it
    insert_after = -1
    for i, line in enumerate(lines[:30]):
        if re.match(r"\*\*Owner\*\*:", line.strip()):
            insert_after = i
            break

    new_line = f"**Authority**: {authority_value}"
    if insert_after >= 0:
        lines.insert(insert_after + 1, new_line)
    else:
        # Fall back: append after the last metadata line in the first 30 lines
        last_meta = -1
        for i, line in enumerate(lines[:30]):
            clean = line.strip()
            if re.match(r"\*\*[^\*]+\*\*:\s*", clean) or re.match(r"[^:]+:\s*.+", clean):
                last_meta = i
        if last_meta >= 0:
            lines.insert(last_meta + 1, new_line)
        else:
            lines.insert(0, new_line)

    return "\n".join(lines)


def _fix_missing_meta_mechanism(content: str) -> str:
    """Append a meta-mechanism reference section to the document.

    Args:
        content: Current file content.

    Returns:
        Updated content string with the reference appended.
    """
    section = (
        "\n## 元机制族引用\n\n"
        "- 元机制族引用：`06-context/30-areas/rfc/active/"
        "pack--egmp-meta-mechanisms--20260216/README.md`\n"
    )
    return content.rstrip("\n") + section


def check_directory(root_path, fix_mode: bool = False):
    total_errors = 0
    total_files = 0
    fix_counts: dict[str, int] = {"authority": 0, "meta_mechanism": 0}

    targets = {
        "00-origin": os.path.join(root_path, "00-origin"),
        "01-philosophy": os.path.join(root_path, "01-philosophy"),
        "02-heaven": os.path.join(root_path, "02-heaven"),
        "03-vision": os.path.join(root_path, "03-vision"),
        "04-governance": os.path.join(root_path, "04-governance"),
        "05-actors": os.path.join(root_path, "05-actors"),
        "06-context": os.path.join(root_path, "06-context"),
        "07-memory": os.path.join(root_path, "07-memory"),
        "08-infrastructure": os.path.join(root_path, "08-infrastructure"),
        "09-output": os.path.join(root_path, "09-output"),
        "10-support": os.path.join(root_path, "10-support"),
    }

    for dir_name, dir_path in targets.items():
        if not os.path.exists(dir_path):
            print(f"⚠️  Directory missing: {dir_name}")
            continue

        contract_path = os.path.join(dir_path, "_contract.md")

        if not os.path.exists(contract_path):
            pass

        for root, _dirs, files in os.walk(dir_path):
            if any(part.startswith(".") for part in root.split(os.sep)):
                continue

            current_contract = None
            check_path = root
            while check_path.startswith(dir_path):
                potential_contract = os.path.join(check_path, "_contract.md")
                if os.path.exists(potential_contract):
                    current_contract = potential_contract
                    break
                check_path = os.path.dirname(check_path)

            rules = []
            if current_contract:
                rules = parse_contract_rules(current_contract)

            for filename in files:
                if filename.startswith("_") or not filename.endswith(".md"):
                    continue

                if (
                    filename.lower() == "readme.md"
                    or filename.lower() == "agents.md"
                    or filename.lower() == "index.md"
                ):
                    continue

                filepath = os.path.join(root, filename)
                relative_filepath = os.path.relpath(filepath, root_path)
                total_files += 1

                content = read_file_content(filepath)
                if content:
                    fm_errors = check_frontmatter(filepath, content)
                    if fm_errors:
                        for err in fm_errors:
                            print(f"  ⚠️  {relative_filepath}: {err}")

                if rules:
                    errors = check_file_compliance(filepath, rules)
                    if errors:
                        print(
                            f"  ❌ {relative_filepath} (Contract: {os.path.basename(current_contract)}):"
                        )
                        for err in errors:
                            print(f"     - {err}")

                        # ── Fix mode ─────────────────────────────────────────
                        if fix_mode and content:
                            updated = content
                            for err in errors:
                                if "Missing required metadata keys:" in err and "Authority" in err:
                                    updated = _fix_missing_authority(filepath, updated)
                                    fix_counts["authority"] += 1
                                elif "Missing meta-mechanism reference" in err:
                                    updated = _fix_missing_meta_mechanism(updated)
                                    fix_counts["meta_mechanism"] += 1
                            if updated != content:
                                try:
                                    with open(filepath, "w", encoding="utf-8") as fh:
                                        fh.write(updated)
                                    print(f"     🔧 Fixed: {relative_filepath}")
                                except OSError as exc:
                                    print(f"     ⚠️  Could not write fix to {relative_filepath}: {exc}")
                        # ─────────────────────────────────────────────────────

                        total_errors += 1
                    else:
                        print(f"  ✅ {relative_filepath}")
                else:
                    metadata = parse_metadata(content) if content else {}
                    if not metadata:
                        print(f"  ❌ {relative_filepath}: Missing Metadata Block")
                        total_errors += 1
                    else:
                        # Global check for required keys
                        normalized_keys = set(metadata.keys())
                        missing_keys = [key for key in REQUIRED_KEYS if key not in normalized_keys]
                        if missing_keys:
                            print(f"  ❌ {relative_filepath}: Missing required keys: {', '.join(missing_keys)}")

                            # ── Fix mode ──────────────────────────────────────
                            if fix_mode and content and "Authority" in missing_keys:
                                updated = _fix_missing_authority(filepath, content)
                                if updated != content:
                                    try:
                                        with open(filepath, "w", encoding="utf-8") as fh:
                                            fh.write(updated)
                                        print(f"     🔧 Fixed Authority: {relative_filepath}")
                                        fix_counts["authority"] += 1
                                    except OSError as exc:
                                        print(f"     ⚠️  Could not write fix to {relative_filepath}: {exc}")
                            # ──────────────────────────────────────────────────

                            total_errors += 1
                        else:
                            if requires_meta_mechanism(metadata, filepath):
                                if not has_meta_mechanism_reference(content):
                                    print(f"  ❌ {relative_filepath}: Missing meta-mechanism reference (DTPM or EGMP Meta-Mechanisms)")

                                    # ── Fix mode ──────────────────────────────
                                    if fix_mode and content:
                                        updated = _fix_missing_meta_mechanism(content)
                                        try:
                                            with open(filepath, "w", encoding="utf-8") as fh:
                                                fh.write(updated)
                                            print(f"     🔧 Fixed meta-mechanism: {relative_filepath}")
                                            fix_counts["meta_mechanism"] += 1
                                        except OSError as exc:
                                            print(f"     ⚠️  Could not write fix to {relative_filepath}: {exc}")
                                    # ──────────────────────────────────────────

                                    total_errors += 1
                                    continue
                            print(f"  ✅ {relative_filepath} (Basic Check)")

    if fix_mode:
        total_fixed = fix_counts["authority"] + fix_counts["meta_mechanism"]
        print(
            f"\n🔧 Auto-fixed {total_fixed} files "
            f"(Authority: {fix_counts['authority']}, "
            f"Meta-mechanism: {fix_counts['meta_mechanism']})"
        )

    return total_errors, total_files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="SharedBrain Governance Compliance Checker"
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Auto-fix common violations (missing Authority field, missing meta-mechanism reference)",
    )
    args = parser.parse_args()
    fix_mode = args.fix

    root = os.getcwd()
    print("🚀 SharedBrain Governance Check v2.0 (L-2 Compliant) 启动...")
    print(f"📂 根目录: {root}")
    if fix_mode:
        print("🔧 Fix mode enabled — common violations will be auto-corrected.")
    print("-" * 50)

    total_errors, total_files = check_directory(root, fix_mode=fix_mode)

    # Emit run summary to GovernanceRegistry (Phase 2)
    if _REGISTRY_AVAILABLE:
        try:
            _registry = _get_registry()
            _registry.emit_run_summary(
                script_id="governance-check.py",
                files_checked=total_files,
                violations=total_errors,
            )
        except Exception:
            pass  # Registry failure must not break governance check

    print("-" * 50)
    print(f"📊 扫描完成: 检查了 {total_files} 个文件")
    if total_errors > 0:
        print(f"💥 发现 {total_errors} 个违规文件！请立即修复。")
        sys.exit(1)
    else:
        print("✨ 系统一致性校验通过。")
        sys.exit(0)
