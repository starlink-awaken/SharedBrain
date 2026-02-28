#!/usr/bin/env python3
"""强制清理 07-memory 的重复目录"""
import os
import shutil

base = "07-memory"

def safe_merge_and_remove(src_name, dst_name):
    src = f"{base}/{src_name}"
    dst = f"{base}/{dst_name}"
    if not os.path.exists(src):
        print(f"  skip {src_name} (not found)")
        return
    os.makedirs(dst, exist_ok=True)
    for item in os.listdir(src):
        s = f"{src}/{item}"
        d = f"{dst}/{item}"
        if not os.path.exists(d):
            shutil.move(s, d)
            print(f"  {src_name}/{item} → {dst_name}/")
    remaining = os.listdir(src)
    if not remaining:
        os.rmdir(src)
        print(f"  removed {src_name}")
    else:
        print(f"  {src_name} still has: {remaining}")

# 合并重复目录
safe_merge_and_remove("06-feedback", "01-feedback")
safe_merge_and_remove("06-memrl", "07-memrl")
safe_merge_and_remove("06-qmd", "11-qmd")
safe_merge_and_remove("10-evidence", "12-evidence")
safe_merge_and_remove("12-archive", "14-archive")
safe_merge_and_remove("17-archive", "14-archive")

print("\n=== 最终结构 ===")
dirs = sorted([d for d in os.listdir(base)
               if os.path.isdir(f"{base}/{d}") and not d.startswith(".")])
for d in dirs:
    print(f"  {d}")
