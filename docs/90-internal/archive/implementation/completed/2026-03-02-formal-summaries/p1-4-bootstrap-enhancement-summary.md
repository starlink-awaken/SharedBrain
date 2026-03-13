---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Updated: '2026-03-14'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: Auto-generated metadata for p1-4-bootstrap-enhancement-summary.md
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# P1.4 增强 bootstrap.py 的符号链接验证和恢复 - 实施总结

## 任务概述

**目标**: 增强 bootstrap.py 的符号链接验证和恢复机制，提高系统启动的可靠性

**日期**: 2026-03-02

**状态**: ✅ 已完成
## 修复方案

### 设计原则

1. **验证优先**: 创建链接后立即验证
2. **自动恢复**: 检测到损坏的链接自动重建
3. **详细日志**: 提供清晰的操作摘要
4. **错误处理**: 正确区分普通输出和错误输出
5. **用户友好**: 提供清晰的警告和建议

### 核心改进

#### 1. 引入 `LinkManager` 类

**设计目标**: 封装符号链接管理逻辑，提供验证和恢复功能

**关键特性**:
- **验证机制**: `verify_symlink()` 方法检查链接是否正确
- **统计跟踪**: 记录每个操作的结果（创建、更新、验证、跳过、失败）
- **摘要报告**: `print_summary()` 方法输出操作摘要

```python
class LinkManager:
    """符号链接管理器，提供验证和恢复功能"""

    def __init__(self, workspace: Path, spore_root: Path):
        self.workspace = workspace
        self.spore_root = spore_root
        self.stats = {
            "total": 0,
            "created": 0,
            "updated": 0,
            "verified": 0,
            "failed": 0,
            "skipped": 0,
        }

    def verify_symlink(self, dst_abs: Path, src_abs: Path) -> bool:
        """验证符号链接是否正确指向源文件"""
        if not dst_abs.is_symlink():
            return False

        try:
            # 获取链接指向的目标
            link_target = dst_abs.resolve()

            # 解析源文件的真实路径
            src_target = src_abs.resolve()

            # 比较是否相同
            return link_target == src_target
        except (OSError, RuntimeError):
            return False
```

#### 2. 增强的 `create_or_update_link` 方法

**改进点**:
- **验证现有链接**: 检查链接是否正确，避免不必要的重建
- **自动恢复**: 检测到损坏的链接时自动重建
- **详细错误处理**: 捕获并报告所有异常
- **状态追踪**: 更新统计信息

```python
def create_or_update_link(self, src: str, dst: str) -> bool:
    """创建或更新符号链接，支持自动恢复"""
    src_abs = self.spore_root / src
    dst_abs = self.workspace / dst

    self.stats["total"] += 1

    # 检查源文件是否存在
    if not src_abs.exists():
        print(f"  ⚠️  [Skip] Source missing: {src}", file=sys.stderr)
        self.stats["skipped"] += 1
        return False

    # 确保目标父目录存在
    try:
        os.makedirs(dst_abs.parent, exist_ok=True)
    except OSError as e:
        print(f"  ❌ [Error] Failed to create directory {dst_abs.parent}: {e}", file=sys.stderr)
        self.stats["failed"] += 1
        return False

    # 检查是否需要更新
    if dst_abs.is_symlink():
        if self.verify_symlink(dst_abs, src_abs):
            print(f"  ✓ [Verify] {dst} -> {src}")
            self.stats["verified"] += 1
            return True
        else:
            print(f"  🔄 [Update] Broken link detected: {dst}")
            try:
                dst_abs.unlink()
            except OSError as e:
                print(f"  ❌ [Error] Failed to remove broken link {dst}: {e}", file=sys.stderr)
                self.stats["failed"] += 1
                return False

    # 创建新链接
    try:
        # 使用相对路径建立链接，增强可移植性
        rel_src = os.path.relpath(src_abs, dst_abs.parent)
        dst_abs.symlink_to(rel_src)

        # 验证链接是否创建成功
        if self.verify_symlink(dst_abs, src_abs):
            print(f"  🔗 [Link] {dst} -> {src}")
            self.stats["created"] += 1
            return True
        else:
            print(f"  ❌ [Error] Link verification failed: {dst}", file=sys.stderr)
            self.stats["failed"] += 1
            return False

    except OSError as e:
        print(f"  ❌ [Error] Failed to create symlink {dst}: {e}", file=sys.stderr)
        self.stats["failed"] += 1
        return False
```

#### 3. 改进的 `genesis_reboot` 函数

**改进点**:
- **BOS_ROOT 验证**: 检查环境变量并给出建议
- **SPORE_ROOT 验证**: 确保源目录存在
- **详细输出**: 显示工作目录和 Spore 根目录
- **正确返回值**: 返回退出码以便脚本集成

```python
def genesis_reboot():
    """Z-Spore 基因自举：初始化解剖学架构的符号链接映射"""
    # 强制获取项目根目录 (BOS_ROOT)
    bos_root = os.environ.get("BOS_ROOT")
    if not bos_root:
        print("⚠️  警告: BOS_ROOT 环境变量未设置，使用当前工作目录。", file=sys.stderr)
        print("   建议设置: export BOS_ROOT=/path/to/SharedBrain", file=sys.stderr)
    WORKSPACE = Path(bos_root) if bos_root else Path.cwd()

    # 核心路径定义
    SPORE_ROOT = WORKSPACE / "nucleus/Z-Spore"

    print("\n" + "🌀"*40)
    print("🌌 [Z-Spore] 正在启动解剖学架构自举 (Genesis Cycle v5.1)...")
    print(f"🏠 工作目录: {WORKSPACE}")
    print(f"🧬 Spore 根目录: {SPORE_ROOT}")
    print("🌀"*40 + "\n")

    # 验证 SPORE_ROOT 是否存在
    if not SPORE_ROOT.exists():
        print(f"❌ [Error] Spore 根目录不存在: {SPORE_ROOT}", file=sys.stderr)
        print(f"   请确保 BOS_ROOT 指向正确的 SharedBrain 根目录。", file=sys.stderr)
        sys.exit(1)

    # ... 创建 LinkManager 并处理链接 ...

    link_manager.print_summary()

    if link_manager.stats["failed"] == 0 and link_manager.stats["skipped"] == 0:
        print("✨ [Z-Spore] 全域解剖学神经接驳完成。系统已实现高保真分层。")
        return 0
    else:
        print("⚠️  [Z-Spore] 神经接驳完成，但存在问题，请检查上述警告。", file=sys.stderr)
        return 1
```
## 优势

### ✅ 验证机制
- 创建链接后立即验证
- 检测损坏的链接
- 避免因损坏链接导致的运行时错误

### ✅ 自动恢复
- 检测到损坏的链接自动重建
- 无需手动干预
- 提高系统启动成功率

### ✅ 详细日志
- 提供清晰的操作摘要
- 区分验证、创建、更新、跳过、失败
- 便于调试和问题追踪

### ✅ 错误处理
- 正确使用 `sys.stderr` 输出错误信息
- 捕获并报告所有异常
- 提供有意义的错误消息

### ✅ 用户友好
- 检测 BOS_ROOT 并给出建议
- 显示工作目录和 Spore 根目录
- 清晰的警告和错误标识

### ✅ 向后兼容
- 功能完全兼容原有设计
- 支持相同的链接列表
- 输出格式保持一致（增强版）
## 使用建议

### 正常使用
```bash
# 设置环境变量并运行
export BOS_ROOT=/path/to/SharedBrain
python3 nucleus/Z-Spore/bootstrap.py
```

### 集成到 CI/CD
```bash
#!/bin/bash
# CI/CD 脚本示例

export BOS_ROOT=$PWD
python3 nucleus/Z-Spore/bootstrap.py

if [ $? -ne 0 ]; then
    echo "❌ Bootstrap failed"
    exit 1
fi

echo "✅ Bootstrap succeeded"
```

### 检查链接状态
```bash
# 快速检查所有符号链接
find nucleus/Z-Microkernel/organs -type l | while read link; do
    if [ ! -e "$link" ]; then
        echo "❌ Broken link: $link"
    fi
done
```
## 下一步

**P1.5**: 修复 CognitiveBus API 不一致问题

**问题描述**:
- `think()` 方法在 Possession 模式下返回 `None`
- API 不可预测，违反物化公理

**计划**:
1. 分析 `CognitiveBus` 的设计意图
2. 实现 `PossessionRequest` 占位对象
3. 更新所有调用方以正确处理返回值
4. 添加测试验证 API 一致性
## 作者说明

本次重构显著改善了 bootstrap.py 的可靠性。通过引入验证和自动恢复机制，系统现在能够：
1. 自动检测损坏的符号链接
2. 自动重建损坏的链接
3. 提供详细的操作日志
4. 正确处理错误情况

这些改进将显著减少因符号链接问题导致的系统启动失败，提高开发和部署的效率。
