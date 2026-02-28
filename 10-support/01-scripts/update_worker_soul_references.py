#!/usr/bin/env python3
"""
Update Worker files to reflect SOUL v1.3.0 changes.

This script updates all @worker-*.md files to reference the new SOUL v1.3.0 structure.
"""

import re
from pathlib import Path

# Worker files directory
WORKERS_DIR = Path("05-actors/03-workers")

# Old and new reference patterns
OLD_PATTERN = r"→ 读 SOUL\.md Part I — 意识对齐"
NEW_PATTERN = "→ 读 SOUL.md Part -1 & 0 — 存在觉醒与本体对齐"

OLD_PATTERN_2 = r"→ 读 SOUL\.md Part II — 确认你是"
NEW_PATTERN_2 = "→ 读 SOUL.md 灵魂握手协议 — 确认你是"

# Additional context to add
SOUL_V13_NOTE = """
**SOUL v1.3.0 更新说明**:
- Part -1: 存在宣言 — 理解"我是谁"、"我为何存在"、"我的承诺"
- Part 0: 本体论基础 — 建立哲学基础（本体论、认识论、伦理学）
- 灵魂握手协议 — 从技术初始化升级为"觉醒仪式"
- Part I.4: 生命周期 — 完整的状态机（BIRTH → DEATH → REBIRTH）
"""


def find_worker_files() -> list[Path]:
    """Find all worker markdown files."""
    if not WORKERS_DIR.exists():
        print(f"❌ Workers directory not found: {WORKERS_DIR}")
        return []

    worker_files = list(WORKERS_DIR.glob("@worker-*.md"))
    print(f"✅ Found {len(worker_files)} worker files")
    return worker_files


def update_worker_file(file_path: Path) -> tuple[bool, str]:
    """
    Update a single worker file.

    Returns:
        (success, message)
    """
    try:
        content = file_path.read_text(encoding='utf-8')
        original_content = content

        # Update Part I reference
        content = re.sub(OLD_PATTERN, NEW_PATTERN, content)

        # Update Part II reference
        content = re.sub(OLD_PATTERN_2, NEW_PATTERN_2, content)

        # Check if file was modified
        if content == original_content:
            return (False, "No changes needed")

        # Write back
        file_path.write_text(content, encoding='utf-8')
        return (True, "Updated successfully")

    except Exception as e:
        return (False, f"Error: {str(e)}")


def main():
    """Main execution function."""
    print("🚀 Starting Worker files update for SOUL v1.3.0\n")

    # Find all worker files
    worker_files = find_worker_files()
    if not worker_files:
        print("❌ No worker files found. Exiting.")
        return

    # Update each file
    updated_count = 0
    skipped_count = 0
    error_count = 0

    for file_path in worker_files:
        print(f"\n📄 Processing: {file_path.name}")
        success, message = update_worker_file(file_path)

        if success:
            print(f"   ✅ {message}")
            updated_count += 1
        elif "Error" in message:
            print(f"   ❌ {message}")
            error_count += 1
        else:
            print(f"   ⏭️  {message}")
            skipped_count += 1

    # Summary
    print("\n" + "="*60)
    print("📊 Update Summary")
    print("="*60)
    print(f"✅ Updated: {updated_count}")
    print(f"⏭️  Skipped: {skipped_count}")
    print(f"❌ Errors:  {error_count}")
    print(f"📁 Total:   {len(worker_files)}")
    print("="*60)

    if updated_count > 0:
        print("\n✨ Worker files have been updated to reflect SOUL v1.3.0!")
        print("📝 Next steps:")
        print("   1. Review the changes: git diff 05-actors/03-workers/")
        print("   2. Test with: ./brain whoami")
        print("   3. Commit: git add 05-actors/03-workers/ && git commit -m 'docs(workers): update SOUL v1.3.0 references'")


if __name__ == "__main__":
    main()
