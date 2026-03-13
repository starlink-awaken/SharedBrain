---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Updated: '2026-03-14'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: Auto-generated metadata for worktree-analysis.md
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



# Git Worktree 混合策略分析

**版本**: 1.0.0
**作者**: @Kiro
**日期**: 2026-03-02
**状态**: 分析报告
## 🤔 核心问题

针对长期大型的任务和工作，是否使用 Git Worktree 会更容易管理？
## 💡 推荐方案：混合策略

### 判断标准

```python
def should_use_worktree(task_info: Dict) -> bool:
    """判断是否使用 Git Worktree"""

    # 1. 项目必须是 Git 仓库
    if not is_git_repo():
        return False

    # 2. 任务时长 > 1 天
    if task_info.get("estimated_duration_hours", 0) > 24:
        return True

    # 3. 任务类型是 feature（而非 bugfix）
    if task_info.get("type") == "feature":
        return True

    # 4. 需要 checkpoint（可恢复）
    if task_info.get("requires_checkpoint", False):
        return True

    # 5. 涉及文件数量 > 10 个
    if len(task_info.get("files", [])) > 10:
        return True

    return False
```

### 使用场景

**使用 Sandbox（短期任务）**：
- 快速修复 bug
- 小规模重构
- 单文件修改
- 实验性尝试

**使用 Git Worktree（长期任务）**：
- 大型功能开发
- 多文件重构
- 需要多次 checkpoint
- 需要与他人协作
## 🔄 WorkspaceManager 增强

```python
class WorkspaceManager(BaseMembrane):
    """工作空间管理器 - 统一接口"""

    def create_workspace(self, agent_id: str, task_id: str,
                        task_info: Dict, mode: str = "auto") -> Workspace:
        """创建工作空间（自动选择类型）"""

        if mode == "auto":
            # 自动判断
            use_worktree = self._should_use_worktree(task_info)
        elif mode == "worktree":
            use_worktree = True
        elif mode == "sandbox":
            use_worktree = False
        else:
            raise ValueError(f"Invalid mode: {mode}")

        if use_worktree:
            print(f"📦 Creating Git Worktree workspace for task {task_id}")
            return WorktreeWorkspace(agent_id, task_id)
        else:
            print(f"📦 Creating Sandbox workspace for task {task_id}")
            writable_files = task_info.get("files", [])
            return WorkspaceSandbox(agent_id, task_id, writable_files)

    def _should_use_worktree(self, task_info: Dict) -> bool:
        """判断是否使用 Git Worktree"""
        # 实现判断逻辑（见上文）
        pass
```
## 🎯 最佳实践

### 1. 分支命名规范
```
task/{task_id}/{agent_id}
```

### 2. 自动清理策略
- 任务完成后自动删除 worktree
- 合并后自动删除分支
- 定期清理孤立的 worktree

### 3. Checkpoint 策略
- 每完成一个子任务就 commit
- Commit message 包含任务信息
- 使用 tag 标记重要的 checkpoint

### 4. 冲突处理
- Worktree 使用 Git merge 处理冲突
- Sandbox 使用自定义的 3-way merge
- 统一的冲突解决接口
## 🎯 结论

混合策略是最佳选择：
- 短期任务（<1天）：使用 Sandbox，快速轻量
- 长期任务（>1天）：使用 Git Worktree，版本控制
- 自动判断：根据任务特性自动选择

这样既保证了短期任务的效率，又为长期任务提供了完整的版本控制能力。

---

**[Kiro 签名]**
文档创建日期: 2026-03-02
版本: 1.0.0
状态: 分析完成
