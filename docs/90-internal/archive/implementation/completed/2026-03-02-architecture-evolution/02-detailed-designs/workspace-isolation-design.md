---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Updated: '2026-03-14'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: Auto-generated metadata for workspace-isolation-design.md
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



# 工作空间隔离系统详细设计

**版本**: 1.0.0
**作者**: @Kiro
**日期**: 2026-03-02
**状态**: 详细设计，待审批
## 🔍 问题分析

多 Worker 协作时的文件系统冲突：
- 同一项目目录：并发冲突，文件锁竞争
- 使用指针：仍然共享底层文件，冲突未解决
- Git Worktree：需要 Git 支持，合并冲突仍需处理
- 完全隔离沙盒：资源消耗大，协作困难
## 📁 各层详解

### Layer 0: Master Workspace

**特征**：
- 位置：项目根目录（如 `/path/to/project`）
- 权限：Worker 只读
- 作用：真实的源代码，所有 Worker 的基准

**实现**：
```python
master_workspace = os.getcwd()  # 项目根目录
```
### Layer 2: Task Shared Workspace

**特征**：
- 位置：`/tmp/sharedbrain/shared/{task_id}/`
- 权限：参与该任务的所有 Agent 可读写
- 作用：Agent 间的"细胞间质"，交换中间结果

**用途**：
- 共享生成的中间文件
- 协作文档
- 任务状态同步
### Layer 4: Master Update

**特征**：
- 位置：项目根目录
- 权限：只有审计通过后才能写入
- 作用：最终的"组织形成"
- 实现：原子性的文件替换
## 🔀 冲突检测与解决

### 冲突的三种类型

1. **无冲突** (No Conflict)
   - 不同 Agent 修改不同文件
   - 处理：直接合并

2. **可自动合并的冲突** (Auto-Mergeable)
   - 不同 Agent 修改同一文件的不同部分
   - 处理：使用 3-way merge 算法

3. **需要人工介入的冲突** (Manual)
   - 不同 Agent 修改同一文件的相同部分
   - 处理：标记冲突，人工审批或 Agent 协商
## ⚡ 性能优化

### 1. 智能文件选择
- 只复制 Agent 声明需要修改的文件
- 其他文件使用只读符号链接

### 2. Reflink 支持（如果文件系统支持）
```python
def copy_with_reflink(src: str, dst: str) -> None:
    """使用 reflink 复制（Copy-on-Write at block level）"""
    try:
        # 尝试 reflink（Btrfs, XFS, APFS 支持）
        subprocess.run(["cp", "--reflink=always", src, dst], check=True)
    except:
        # 降级到普通复制
        shutil.copy2(src, dst)
```

### 3. 延迟清理
- Agent 完成后不立即删除私有工作空间
- 保留一段时间用于调试和回滚
- 定期由 D-Excretion 清理

### 4. 资源限制
```python
# 每个 Agent 的私有工作空间大小限制
MAX_WORKSPACE_SIZE = 1 * 1024 * 1024 * 1024  # 1GB

def check_workspace_size(workspace_dir: str) -> int:
    """检查工作空间大小"""
    total_size = 0
    for root, dirs, files in os.walk(workspace_dir):
        for file in files:
            total_size += os.path.getsize(os.path.join(root, file))
    return total_size

def enforce_size_limit(agent_id: str, task_id: str) -> bool:
    """强制大小限制"""
    workspace_dir = f"/tmp/sharedbrain/workspaces/{agent_id}/{task_id}/"
    size = check_workspace_size(workspace_dir)

    if size > MAX_WORKSPACE_SIZE:
        # 拒绝任务或触发清理
        return False
    return True
```

---

**[Kiro 签名]**
文档创建日期: 2026-03-02
版本: 1.0.0
状态: 待审批
