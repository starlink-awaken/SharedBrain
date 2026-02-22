import os
import re
import shutil
from pathlib import Path

# White list of allowed RFC statuses
WHITE_LIST = ["DRAFT", "REVIEW", "APPROVED", "IMPLEMENTED", "BLOCKED", "SUPERSEDED", "ARCHIVED"]

# Mapping for non-compliant statuses
MAPPING = {
    "ACTIVE": "IMPLEMENTED",
    "PENDING": "REVIEW",
    "REVIEWING": "REVIEW",
    "REVIEWED": "REVIEW",
    "COMPLETE": "IMPLEMENTED",
    "COMPLETED": "IMPLEMENTED",
    "APPROVED_WITH_CONDITIONS": "APPROVED",
}

# Lifecycle State Machine (Valid Transitions)
# Source -> [Allowed Targets]
VALID_TRANSITIONS = {
    "DRAFT": ["REVIEW", "ARCHIVED"],
    "REVIEW": ["APPROVED", "BLOCKED", "DRAFT"],
    "APPROVED": ["IMPLEMENTED", "SUPERSEDED", "ARCHIVED"],
    "IMPLEMENTED": ["SUPERSEDED", "ARCHIVED"],
    "BLOCKED": ["REVIEW", "ARCHIVED"],
    "SUPERSEDED": ["ARCHIVED"],
    "ARCHIVED": [],  # End state
}

ARCHIVE_DIR = "06-context/30-areas/rfc/archive"


def converge_rfc_status(root_dir):
    pattern = re.compile(r"^(Status:\s*)(.*)$", re.MULTILINE)

    # Ensure archive directory exists
    archive_path = Path(ARCHIVE_DIR)
    archive_path.mkdir(parents=True, exist_ok=True)

    for root, _, files in os.walk(root_dir):
        # Skip archive dir to prevent recursion loops if running from higher level
        if "archive" in root:
            continue

        for file in files:
            if file.endswith(".md"):
                filepath = os.path.join(root, file)
                process_rfc_file(filepath, pattern, archive_path)


def process_rfc_file(filepath, pattern, archive_path):
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    current_status = "UNKNOWN"

    def replace_status(match):
        nonlocal current_status
        prefix = match.group(1)
        old_status = match.group(2).strip().upper()

        # 1. Map non-compliant statuses
        if old_status in MAPPING:
            new_status = MAPPING[old_status]
            print(f"[{Path(filepath).name}] Mapping: {old_status} -> {new_status}")
            current_status = new_status
            return f"{prefix}{new_status}"

        # 2. Check whitelist
        if old_status in WHITE_LIST:
            current_status = old_status
            return match.group(0)

        # 3. Fuzzy extraction
        for s in WHITE_LIST:
            if s in old_status:
                print(f"[{Path(filepath).name}] Extracted: {old_status} -> {s}")
                current_status = s
                return f"{prefix}{s}"

        print(f"[{Path(filepath).name}] ⚠️ Unknown Status: {old_status}")
        current_status = old_status
        return match.group(0)

    new_content = pattern.sub(replace_status, content)

    # Update file if changed
    if new_content != content:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(new_content)

    # 4. Physical Archival
    if current_status in ["ARCHIVED", "SUPERSEDED"]:
        filename = os.path.basename(filepath)
        dest_path = archive_path / filename
        print(f"[{filename}] 📦 Archiving to {dest_path}")
        try:
            shutil.move(filepath, dest_path)
        except Exception as e:
            print(f"[{filename}] ❌ Archival failed: {e}")


if __name__ == "__main__":
    converge_rfc_status("06-context/30-areas/rfc/active")
