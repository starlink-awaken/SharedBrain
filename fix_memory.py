#!/usr/bin/env python3
"""一次性清理 07-memory 目录的编号混乱问题"""
import os
import shutil

base = "07-memory"

def ls(d):
    p = os.path.join(base, d)
    if os.path.exists(p):
        return sorted(os.listdir(p))
    return None

# 1. 诊断当前状态
print("=== 当前状态 ===")
dirs = sorted([d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d)) and not d.startswith(".")])
for d in dirs:
    contents = ls(d)
    print(f"  {d}: {contents[:3] if contents else '[]'}{'...' if contents and len(contents) > 3 else ''}")

# 2. 清理重复/空目录
print("\n=== 清理阶段 ===")

# 06-feedback: terminology-reports 已在 01-feedback 中了吗？
tr_in_01 = os.path.exists(f"{base}/01-feedback/terminology-reports")
tr_in_06 = os.path.exists(f"{base}/06-feedback/terminology-reports")
if tr_in_06 and not tr_in_01:
    shutil.move(f"{base}/06-feedback/terminology-reports", f"{base}/01-feedback/terminology-reports")
    print("  moved 06-feedback/terminology-reports → 01-feedback/")
if os.path.exists(f"{base}/06-feedback"):
    try:
        os.rmdir(f"{base}/06-feedback")
        print("  removed empty 06-feedback")
    except Exception:
        print(f"  06-feedback not empty: {os.listdir(base+'/06-feedback')}")

# 06-memrl vs 07-memrl: 06-memrl 是旧的，07-memrl 是新的
if os.path.exists(f"{base}/06-memrl") and os.path.exists(f"{base}/07-memrl"):
    # 合并 06-memrl 内容到 07-memrl
    for item in os.listdir(f"{base}/06-memrl"):
        src = f"{base}/06-memrl/{item}"
        dst = f"{base}/07-memrl/{item}"
        if not os.path.exists(dst):
            shutil.move(src, dst)
            print(f"  merged 06-memrl/{item} → 07-memrl/")
    try:
        shutil.rmtree(f"{base}/06-memrl")
        print("  removed 06-memrl")
    except Exception as e:
        print(f"  error removing 06-memrl: {e}")

# 06-qmd: 内容应已在 11-qmd，删除
if os.path.exists(f"{base}/06-qmd") and os.path.exists(f"{base}/11-qmd"):
    # 合并任何 06-qmd 独有内容
    for item in os.listdir(f"{base}/06-qmd"):
        src = f"{base}/06-qmd/{item}"
        dst = f"{base}/11-qmd/{item}"
        if not os.path.exists(dst):
            shutil.move(src, dst)
            print(f"  merged 06-qmd/{item} → 11-qmd/")
    shutil.rmtree(f"{base}/06-qmd")
    print("  removed 06-qmd")

# 10-evidence: 空目录（已确认），删除
if os.path.exists(f"{base}/10-evidence"):
    contents = os.listdir(f"{base}/10-evidence")
    if not contents:
        os.rmdir(f"{base}/10-evidence")
        print("  removed empty 10-evidence")
    else:
        # 合并到 12-evidence
        for item in contents:
            src = f"{base}/10-evidence/{item}"
            dst = f"{base}/12-evidence/{item}"
            if not os.path.exists(dst):
                shutil.move(src, dst)
        shutil.rmtree(f"{base}/10-evidence")
        print("  merged 10-evidence → 12-evidence")

# 12-archive vs 14-archive vs 17-archive: 保留内容最多的，合并其他
archive_dirs = [(d, ls(d)) for d in ["12-archive", "14-archive", "17-archive"] if ls(d) is not None]
print(f"  archive dirs: {[(d, len(c)) for d, c in archive_dirs]}")
# 目标：统一到 14-archive
target_archive = "14-archive"
os.makedirs(f"{base}/{target_archive}", exist_ok=True)
for d, contents in archive_dirs:
    if d == target_archive:
        continue
    for item in (contents or []):
        src = f"{base}/{d}/{item}"
        dst = f"{base}/{target_archive}/{item}"
        if not os.path.exists(dst):
            shutil.move(src, dst)
            print(f"  merged {d}/{item} → {target_archive}/")
    try:
        shutil.rmtree(f"{base}/{d}")
        print(f"  removed {d}")
    except Exception as e:
        print(f"  error removing {d}: {e}")

# 3. 最终重命名：确保序列连续
print("\n=== 最终状态 ===")
dirs = sorted([d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d)) and not d.startswith(".")])
for d in dirs:
    print(f"  {d}")
