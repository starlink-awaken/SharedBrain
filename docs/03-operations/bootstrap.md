---
Type: Law
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L2
Constraint: "[!]"
Membrane:
  Protocol: Standard_Contract_v1
  Interfaces:
  - name: lint
    hook: Z-Spore/engine/primordial_toolkit.py
    desc: 根据此标准执行格式化或规范检查。
  Constraints:
  - trigger: POST_WRITE
    action: audit_compliance
    desc: 产出物必须 100% 符合此标准细则。
Class: Gene
Created: '2026-03-02'
Updated: '2026-03-02'
Version: 1.0.0
Upstream: Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-01_architecture_standard.md
Summary: B-OS 引导系统使用指南，说明如何管理和维护符号链接映射
Tags:
- bootstrap
- usage
- operations
---

# Bootstrap Usage Guide

This guide explains how to use the bootstrap system in B-OS, which manages the symbolic link mapping between the Z-Spore seed repository and the active Z-Microkernel runtime.

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
Bootstrap_System(Operation) :
    Define(LinkManager) : Manage(SymbolicLinks) ↔ System_Anatomy
    Define(Create_Operation) : SeedCode → RuntimeCode
    Define(Update_Operation) : RuntimeCode → Latest_SeedCode
    Define(Verify_Operation) : Validate(Link_Integrity) ∧ Report(Statistics)
□ (Bootstrap_Complete ↔ ∀ link ∈ System: link.is_valid())
Constraint: "[!]" (Link_Integrity_Required)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!!]** | **单数据源**: 所有运行时代码必须来自单一 seed 仓库，禁止直接修改运行时代码。 | MANDATORY |
| **[!]** | **链接验证**: 所有符号链接必须在引导过程中验证完整性。 | MANDATORY |
| **[!]** | **原子操作**: 创建和更新操作必须是原子性的，确保系统一致性。 | MANDATORY |
| **[?]** | **性能监控**: 引导操作必须记录指标和统计信息。 | OPTIONAL |

## Overview

The bootstrap system (`nucleus/Z-Spore/bootstrap.py`) manages the anatomy of B-OS by creating and maintaining symbolic links that map:
- **Seed code** in `nucleus/Z-Spore/` (the repository)
- **Runtime code** in `nucleus/Z-Microkernel/` (the active system)

This design allows for:
- Clean separation of seed code and runtime code
- Easy updates and rollbacks
- Clear version control
- Single source of truth (SSOT) architecture

## Quick Start

### Running Bootstrap

```bash
# Set BOS_ROOT if not already set
export BOS_ROOT=/path/to/SharedBrain

# Run bootstrap from the B-OS root
cd $BOS_ROOT
python3 -m nucleus.Z_Spore.bootstrap
```

Or import and call directly:

```python
from nucleus.Z_Spore.bootstrap import genesis_reboot

genesis_reboot()
```

## LinkManager Class

The `LinkManager` class provides the core functionality for managing symbolic links.

### Initialization

```python
from pathlib import Path
from nucleus.Z_Spore.bootstrap import LinkManager

workspace = Path("/path/to/SharedBrain")
spore_root = workspace / "nucleus/Z-Spore"

manager = LinkManager(workspace, spore_root)
```

### Creating/Updating Links

```python
# Create or update a single link
success = manager.create_or_update_link(
    src="engine/env_resolver.py",  # Source path (relative to spore_root)
    dst="nucleus/Z-Microkernel/organs/env_resolver.py"  # Destination (relative to workspace)
)

if success:
    print("Link created/updated successfully")
else:
    print("Link creation failed")
```

### Verifying Links

```python
from nucleus.Z_Spore.bootstrap import LinkManager

manager = LinkManager(workspace, spore_root)

# Verify if a symlink points to the correct target
is_valid = manager.verify_symlink(
    dst_abs=Path("/path/to/destination/link.py"),
    src_abs=Path("/path/to/source/file.py")
)

if is_valid:
    print("Link is valid")
else:
    print("Link is broken or points to wrong target")
```

### Viewing Statistics

```python
manager.print_summary()
```

**Output:**
```
============================================================
📊 [LinkManager] 操作摘要
============================================================
  总处理数: 22
  新建链接: 5
  更新链接: 0
  验证通过: 17
  跳过:     0
  失败:     0
============================================================
```

## Anatomy Mapping

The bootstrap system manages multiple categories of links:

### 1. Engine Neural Connections (SSOT Mapping)

Maps engine components from Z-Spore to Z-Microkernel:

```python
engines = [
    ("init/bootloader.py", "nucleus/Z-Microkernel/organs/bootloader.py"),
    ("engine/env_resolver.py", "nucleus/Z-Microkernel/organs/env_resolver.py"),
    ("engine/llm_adapter.py", "nucleus/Z-Microkernel/organs/llm_adapter.py"),
    ("init/base_membrane.py", "nucleus/Z-Microkernel/organs/base_membrane.py"),
    ("engine/cognitive_bus.py", "nucleus/Z-Microkernel/organs/cognitive_bus.py"),
    # ... more engine mappings
]
```

### 2. Organ Runtime Integration

Maps runtime organs:

```python
organs = [
    ("init/bootloader.py", "organs/D-Execution/organs/bootloader.py"),
    ("engine/env_resolver.py", "organs/D-Execution/organs/env_resolver.py"),
    ("engine/cognitive_bus.py", "organs/D-Execution/organs/cognitive_bus.py"),
    # ... more organ mappings
]
```

### 3. DNA Inheritance

Maps DNA patterns:

```python
dna = [
    ("dna/01-mutation-protocols.json", "organs/D-Metabolism/data/mutation-protocols.json"),
    ("dna/02-energy-taxation.json", "organs/D-Metabolism/data/energy-taxation.json"),
    # ... more DNA mappings
]
```

## LinkManager Behavior

### Automatic Features

1. **Validation**: Every link is verified after creation
2. **Recovery**: Broken links are automatically detected and repaired
3. **Statistics**: Detailed tracking of all operations
4. **Idempotency**: Safe to run multiple times
5. **Error Handling**: Graceful handling of failures with clear messages

### Link States

A link can be in one of these states:

- **Created**: New link created successfully
- **Verified**: Existing link validated as correct
- **Updated**: Broken or incorrect link repaired
- **Skipped**: Source file missing
- **Failed**: Creation/update failed due to error

### Error Messages

**Missing source:**
```
⚠️  [Skip] Source missing: non_existent.py
```

**Broken link detected:**
```
🔄 [Update] Broken link detected: target/link.py
```

**Successful creation:**
```
🔗 [Link] target/link.py -> source.py
```

**Successful verification:**
```
✓ [Verify] target/link.py -> source.py
```

**Error:**
```
❌ [Error] Failed to create symlink target/link.py: [Error details]
```

## Advanced Usage

### Custom Link Management

```python
from nucleus.Z_Spore.bootstrap import LinkManager

manager = LinkManager(workspace, spore_root)

# Define custom mappings
custom_mappings = [
    ("custom/module.py", "target/custom-link.py"),
    ("custom/config.yaml", "config/custom-config.yaml"),
]

# Create all mappings
for src, dst in custom_mappings:
    manager.create_or_update_link(src, dst)

# Print summary
manager.print_summary()
```

### Batch Operations

```python
import os

manager = LinkManager(workspace, spore_root)

# Process all Python files in a directory
source_dir = spore_root / "custom"
target_dir = workspace / "target"

for file in source_dir.glob("*.py"):
    dst_rel = target_dir / file.name
    manager.create_or_update_link(
        src=str(file.relative_to(spore_root)),
        dst=str(dst_rel.relative_to(workspace))
    )
```

## Troubleshooting

### Broken Symlinks

**Symptoms:**
- Links pointing to non-existent files
- "Broken link detected" messages

**Solution:**
```bash
# Run bootstrap to repair
python3 -m nucleus.Z_Spore.bootstrap

# Or manually remove and recreate
rm /path/to/broken/link
# Bootstrap will recreate it
```

### Permission Errors

**Symptoms:**
- "Permission denied" when creating links
- Failed link creation

**Solution:**
```bash
# Check permissions
ls -la nucleus/Z-Microkernel/organs/

# Fix permissions if needed
chmod 755 nucleus/Z-Microkernel/organs/
```

### Missing Source Files

**Symptoms:**
- "Source missing" warnings
- Links not created

**Solution:**
- Ensure source files exist in `nucleus/Z-Spore/`
- Check file paths are correct
- Verify Z-Spore repository is complete

## Best Practices

1. **Always set BOS_ROOT** before running bootstrap
2. **Run bootstrap after updates** to Z-Spore
3. **Check the summary** after running bootstrap
4. **Fix errors immediately** to prevent cascading issues
5. **Use relative paths** for portability (LinkManager does this automatically)

## Integration with Development Workflow

### After Pulling Changes

```bash
cd $BOS_ROOT
git pull
python3 -m nucleus.Z_Spore.bootstrap
```

### Before Committing

```bash
# Verify links are correct
python3 -m nucleus.Z_Spore.bootstrap

# Check status
git status
```

### Development Setup

```bash
# 1. Clone repository
git clone <repo-url> SharedBrain
cd SharedBrain

# 2. Set up environment
export BOS_ROOT=$(pwd)
export CC_SWITCH_DB=/path/to/cc-switch.db

# 3. Run bootstrap
python3 -m nucleus.Z_Spore.bootstrap

# 4. Verify installation
python3 -m pytest tests/unit/microkernel/engine/ -v
```

## Architecture Notes

### Why Symbolic Links?

1. **Single Source of Truth**: Code exists in one place (Z-Spore)
2. **Version Control**: Clear history and diff tracking
3. **Rollback Safety**: Easy to revert changes
4. **Disk Efficiency**: No file duplication
5. **Update Simplicity**: One update propagates everywhere

### LinkManager Improvements (P1.4)

- **Verification**: Links are validated after creation
- **Recovery**: Automatic repair of broken links
- **Observability**: Detailed statistics and logging
- **Robustness**: Better error handling
- **Replaces Regular Files**: Can replace files with symlinks

## API Reference

### LinkManager

```python
class LinkManager:
    def __init__(self, workspace: Path, spore_root: Path)
    def verify_symlink(self, dst_abs: Path, src_abs: Path) -> bool
    def create_or_update_link(self, src: str, dst: str) -> bool
    def print_summary(self) -> None
```

### genesis_reboot()

```python
def genesis_reboot() -> None
```

Main bootstrap function that sets up all anatomy mappings.

## Support

For issues:
1. Check the LinkManager summary output
2. Verify BOS_ROOT is set correctly
3. Ensure source files exist in Z-Spore
4. Check file permissions
5. Review error messages for guidance
