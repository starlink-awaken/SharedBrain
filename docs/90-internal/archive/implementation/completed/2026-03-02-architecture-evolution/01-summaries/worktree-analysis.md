---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for worktree-analysis.md'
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

---

## 📋 概述

本文档分析了 Git Worktree 与 Sandbox 的混合使用策略，为长期大型任务提供更好的版本控制和管理能力。

---

## 🤔 核心问题

针对长期大型的任务和工作，是否使用 Git Worktree 会更容易管理？

---

## 📊 Worktree vs Sandbox 对比

| 维度 | Sandbox | Git Worktree | 混合策略 |
|------|---------|--------------|----------|
| 创建速度 | 快（<1秒） | 慢（需要 checkout） | 根据任务类型选择 |
| 版本控制 | 无 | 完整的 Git 历史 | 长期任务用 Worktree |
| 磁盘占用 | 小（只复制修改文件） | 大（完整工作树） | 短期用 Sandbox |
| 协作能力 | 弱 | 强（可以 push/pull） | 需要协作用 Worktree |
| 清理复杂度 | 简单（删除目录） | 复杂（需要清理分支） | 自动化清理 |
| Checkpoint | 需要手动实现 | 天然支持（commit） | 长期任务受益 |
| 适用场景 | 短期任务（<1天） | 长期任务（>1天） | 自动判断 |

---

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

---

## 🔧 WorktreeWorkspace 实现

```python
class WorktreeWorkspace(BaseMembrane):
    """Git Worktree 工作空间"""

    def __init__(self, agent_id: str, task_id: str):
        super().__init__(metadata_path="D-Execution/organs/worktree_workspace.py")
        self.agent_id = agent_id
        self.task_id = task_id

        self.branch_name = f"task/{task_id}/{agent_id}"
        self.worktree_path = f"/tmp/sharedbrain/worktrees/{task_id}_{agent_id}/"

    def enter(self) -> None:
        """创建 Git Worktree"""
        self._constraint_check(f"enter_worktree: {self.agent_id}/{self.task_id}")

        # 1. 创建分支
        subprocess.run(
            ["git", "branch", self.branch_name],
            check=True
        )

        # 2. 创建 Worktree
        subprocess.run(
            ["git", "worktree", "add", self.worktree_path, self.branch_name],
            check=True
        )

        # 3. 切换工作目录
        os.chdir(self.worktree_path)

        print(f"✅ Entered worktree: {self.worktree_path}")

    def exit(self) -> str:
        """提交并返回 staging_id"""
        self._constraint_check(f"exit_worktree: {self.agent_id}/{self.task_id}")

        # 1. 提交所有修改
        subprocess.run(["git", "add", "."], check=True)
        subprocess.run(
            ["git", "commit", "-m", f"Task {self.task_id} by {self.agent_id}"],
            check=True
        )

        # 2. 生成 diff
        diff_output = subprocess.run(
            ["git", "diff", "HEAD~1", "HEAD"],
            capture_output=True,
            text=True,
            check=True
        ).stdout

        # 3. 创建 Staging
        staging_id = f"staging_{int(time.time())}_{self.agent_id}"
        staging_dir = f"/tmp/sharedbrain/staging/{staging_id}/"
        os.makedirs(staging_dir, exist_ok=True)

        # 4. 保存 diff 和元数据
        with open(os.path.join(staging_dir, "diff.patch"), "w") as f:
            f.write(diff_output)

        metadata = {
            "agent_id": self.agent_id,
            "task_id": self.task_id,
            "branch": self.branch_name,
            "worktree_path": self.worktree_path,
            "timestamp": time.time()
        }
        with open(os.path.join(staging_dir, "metadata.json"), "w") as f:
            json.dump(metadata, f, indent=2)

        # 5. 切换回主工作空间
        os.chdir(os.getcwd())

        print(f"✅ Exited worktree, staging: {staging_id}")
        return staging_id

    def cleanup(self) -> None:
        """清理 Worktree 和分支"""
        # 1. 删除 Worktree
        subprocess.run(
            ["git", "worktree", "remove", self.worktree_path],
            check=True
        )

        # 2. 删除分支
        subprocess.run(
            ["git", "branch", "-D", self.branch_name],
            check=True
        )

        print(f"✅ Cleaned up worktree: {self.worktree_path}")
```

---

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

---

## 📈 优势与劣势

### Git Worktree 的优势

1. **完整的版本控制**：每次修改都有 commit 历史
2. **天然的 Checkpoint**：可以随时回滚到任何 commit
3. **协作友好**：可以 push 到远程，与他人协作
4. **分支隔离**：不影响主分支，可以并行开发
5. **审计友好**：完整的 Git 历史作为审计证据

### Git Worktree 的劣势

1. **创建慢**：需要 checkout，比 Sandbox 慢
2. **磁盘占用大**：完整的工作树，占用更多空间
3. **清理复杂**：需要删除 worktree 和分支
4. **依赖 Git**：项目必须是 Git 仓库

---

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

---

## 📊 性能对比

| 操作 | Sandbox | Git Worktree |
|------|---------|--------------|
| 创建时间 | 0.5 秒 | 2-5 秒 |
| 磁盘占用 | 10-50 MB | 100-500 MB |
| 清理时间 | 0.1 秒 | 1-2 秒 |
| Checkpoint | 手动实现 | 天然支持 |
| 版本控制 | 无 | 完整 |

---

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
