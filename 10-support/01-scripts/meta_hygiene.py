import os
import re
from pathlib import Path

ROOT_DIR = Path("/Volumes/Model/Workspace/SharedBrain")


def heal_content(content):
    # 1. 修复递归转义和多余的连字符/引号
    # 匹配 Owner: 后面跟着各种混乱的引号和连字符组合
    pattern = r"Owner:\s*['\"]+@['\"]*Prime['\"]*.*"
    if re.search(pattern, content):
        content = re.sub(pattern, "Owner: '@Prime'", content)

    # 2. 修复 Worker 的类似问题
    worker_pattern = r"Owner:\s*['\"]+@['\"]*(Worker-[a-zA-Z0-9-]+)['\"]*.*"
    content = re.sub(worker_pattern, r"Owner: '@\1'", content)

    return content


def run_hygiene():
    print("[MetaHygiene] Starting system-wide metadata healing...")
    count = 0
    for root, _, files in os.walk(ROOT_DIR):
        if any(x in root for x in [".git", "node_modules", "99-backup", "07-memory/04-backups"]):
            continue
        for file in files:
            if not file.endswith(".md"):
                continue
            path = Path(root) / file
            try:
                content = path.read_text(encoding="utf-8")
                new_content = heal_content(content)

                if new_content != content:
                    path.write_text(new_content, encoding="utf-8")
                    print(f"  Fixed: {path.relative_to(ROOT_DIR)}")
                    count += 1
            except Exception as e:
                continue
    print(f"[MetaHygiene] Completed. Healed {count} files.")


if __name__ == "__main__":
    run_hygiene()
