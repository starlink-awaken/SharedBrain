---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for workspace-isolation-design.md'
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

---

## 📋 概述

本文档详细描述 SharedBrain 的分层工作空间隔离系统，解决多 Worker 协作时的文件系统冲突问题。

---

## 🔍 问题分析

多 Worker 协作时的文件系统冲突：
- 同一项目目录：并发冲突，文件锁竞争
- 使用指针：仍然共享底层文件，冲突未解决
- Git Worktree：需要 Git 支持，合并冲突仍需处理
- 完全隔离沙盒：资源消耗大，协作困难

---

## 💡 推荐方案：分层工作空间 + Copy-on-Write

### 五层工作空间架构

```
Layer 0: Master Workspace (主工作空间)
    ↓ 只读
Layer 1: Agent Private Workspace (Agent 私有工作空间)
    ↓ 独占读写
Layer 2: Task Shared Workspace (任务共享工作空间)
    ↓ 任务内共享
Layer 3: Audit Staging Area (审计暂存区)
    ↓ 等待审计
Layer 4: Master Update (主工作空间更新)
```

---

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

---

### Layer 1: Agent Private Workspace

**特征**：
- 位置：`/tmp/sharedbrain/workspaces/{agent_id}/{task_id}/`
- 权限：该 Agent 独占读写
- 作用：Agent 的"细胞质"，独立修改文件
- 实现：Copy-on-Write（只复制需要修改的文件）

**目录结构**：
```
/tmp/sharedbrain/workspaces/
├── kiro-cli/
│   ├── task_001/
│   │   ├── src/           # 复制的可写文件
│   │   ├── tests/         # 复制的可写文件
│   │   └── README.md -> /path/to/project/README.md  # 只读符号链接
│   └── task_002/
└── claude-code/
    └── task_003/
```

---

### Layer 2: Task Shared Workspace

**特征**：
- 位置：`/tmp/sharedbrain/shared/{task_id}/`
- 权限：参与该任务的所有 Agent 可读写
- 作用：Agent 间的"细胞间质"，交换中间结果

**用途**：
- 共享生成的中间文件
- 协作文档
- 任务状态同步

---

### Layer 3: Audit Staging Area

**特征**：
- 位置：`/tmp/sharedbrain/staging/{staging_id}/`
- 权限：只读（对 Worker），D-Immunity 可读写
- 作用：合并后的结果，等待审计

**内容**：
```
/tmp/sharedbrain/staging/staging_001/
├── changes/           # 修改的文件
├── metadata.json      # 元数据（agent_id, task_id, timestamp）
└── diff.patch         # 与 Master 的 diff
```

---

### Layer 4: Master Update

**特征**：
- 位置：项目根目录
- 权限：只有审计通过后才能写入
- 作用：最终的"组织形成"
- 实现：原子性的文件替换

---

## 💻 WorkspaceSandbox 实现

```python
class WorkspaceSandbox(BaseMembrane):
    """工作空间沙盒 - Agent 的"细胞膜""""

    def __init__(self, agent_id: str, task_id: str, writable_files: List[str]):
        super().__init__(metadata_path="D-Execution/organs/workspace_sandbox.py")
        self.agent_id = agent_id
        self.task_id = task_id
        self.writable_files = writable_files

        self.master_workspace = os.getcwd()
        self.private_workspace = f"/tmp/sharedbrain/workspaces/{agent_id}/{task_id}/"
        self.shared_workspace = f"/tmp/sharedbrain/shared/{task_id}/"

    def enter(self) -> None:
        """进入沙盒 - 创建私有工作空间"""
        self._constraint_check(f"enter_sandbox: {self.agent_id}/{self.task_id}")

        # 1. 创建私有目录
        os.makedirs(self.private_workspace, exist_ok=True)

        # 2. 创建共享目录（如果不存在）
        os.makedirs(self.shared_workspace, exist_ok=True)

        # 3. 复制可写文件（Copy-on-Write）
        for file_path in self.writable_files:
            src = os.path.join(self.master_workspace, file_path)
            dst = os.path.join(self.private_workspace, file_path)

            # 创建目录
            os.makedirs(os.path.dirname(dst), exist_ok=True)

            # 复制文件
            if os.path.exists(src):
                shutil.copy2(src, dst)

        # 4. 创建只读符号链接（其他文件）
        for root, dirs, files in os.walk(self.master_workspace):
            for file in files:
                rel_path = os.path.relpath(os.path.join(root, file), self.master_workspace)

                # 跳过已复制的文件
                if rel_path in self.writable_files:
                    continue

                # 创建符号链接
                src = os.path.join(self.master_workspace, rel_path)
                dst = os.path.join(self.private_workspace, rel_path)

                os.makedirs(os.path.dirname(dst), exist_ok=True)
                if not os.path.exists(dst):
                    os.symlink(src, dst)

        # 5. 切换工作目录
        os.chdir(self.private_workspace)

        print(f"✅ Entered sandbox: {self.private_workspace}")

    def exit(self) -> str:
        """退出沙盒 - 提交修改到 Staging"""
        self._constraint_check(f"exit_sandbox: {self.agent_id}/{self.task_id}")

        # 1. 收集修改的文件
        modified_files = self._get_modified_files()

        # 2. 创建 Staging
        staging_id = f"staging_{int(time.time())}_{self.agent_id}"
        staging_dir = f"/tmp/sharedbrain/staging/{staging_id}/"
        os.makedirs(staging_dir, exist_ok=True)

        # 3. 复制修改的文件到 Staging
        changes_dir = os.path.join(staging_dir, "changes")
        os.makedirs(changes_dir, exist_ok=True)

        for file_path in modified_files:
            src = os.path.join(self.private_workspace, file_path)
            dst = os.path.join(changes_dir, file_path)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)

        # 4. 生成元数据
        metadata = {
            "agent_id": self.agent_id,
            "task_id": self.task_id,
            "timestamp": time.time(),
            "modified_files": modified_files
        }
        with open(os.path.join(staging_dir, "metadata.json"), "w") as f:
            json.dump(metadata, f, indent=2)

        # 5. 生成 diff
        self._generate_diff(staging_dir, modified_files)

        # 6. 切换回主工作空间
        os.chdir(self.master_workspace)

        print(f"✅ Exited sandbox, staging: {staging_id}")
        return staging_id

    def _get_modified_files(self) -> List[str]:
        """获取修改的文件列表"""
        modified = []
        for file_path in self.writable_files:
            private_file = os.path.join(self.private_workspace, file_path)
            master_file = os.path.join(self.master_workspace, file_path)

            if not os.path.exists(private_file):
                continue

            # 比较文件内容
            if not os.path.exists(master_file):
                # 新文件
                modified.append(file_path)
            else:
                # 检查是否修改
                if not filecmp.cmp(private_file, master_file, shallow=False):
                    modified.append(file_path)

        return modified

    def _generate_diff(self, staging_dir: str, modified_files: List[str]) -> None:
        """生成 diff 文件"""
        diff_lines = []
        for file_path in modified_files:
            private_file = os.path.join(self.private_workspace, file_path)
            master_file = os.path.join(self.master_workspace, file_path)

            if not os.path.exists(master_file):
                # 新文件
                with open(private_file, "r") as f:
                    content = f.read()
                diff_lines.append(f"--- /dev/null\n+++ {file_path}\n{content}")
            else:
                # 修改的文件
                result = subprocess.run(
                    ["diff", "-u", master_file, private_file],
                    capture_output=True,
                    text=True
                )
                diff_lines.append(result.stdout)

        with open(os.path.join(staging_dir, "diff.patch"), "w") as f:
            f.write("\n".join(diff_lines))
```

---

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

---

### ConflictResolver 实现

```python
class ConflictResolver(BaseMembrane):
    """冲突解决器"""

    def detect_conflicts(self, staging_ids: List[str]) -> List[Dict]:
        """检测冲突"""
        conflicts = []
        file_to_stagings = {}

        # 1. 收集每个文件被哪些 staging 修改
        for staging_id in staging_ids:
            metadata = self._load_metadata(staging_id)
            for file_path in metadata["modified_files"]:
                if file_path not in file_to_stagings:
                    file_to_stagings[file_path] = []
                file_to_stagings[file_path].append(staging_id)

        # 2. 检测冲突
        for file_path, stagings in file_to_stagings.items():
            if len(stagings) > 1:
                # 多个 staging 修改了同一文件
                conflict_type = self._analyze_conflict(file_path, stagings)
                conflicts.append({
                    "file": file_path,
                    "stagings": stagings,
                    "type": conflict_type
                })

        return conflicts

    def _analyze_conflict(self, file_path: str, staging_ids: List[str]) -> str:
        """分析冲突类型"""
        # 读取所有版本
        versions = []
        for staging_id in staging_ids:
            staging_dir = f"/tmp/sharedbrain/staging/{staging_id}/"
            file_content = self._read_file(
                os.path.join(staging_dir, "changes", file_path)
            )
            versions.append(file_content)

        # 尝试 3-way merge
        try:
            merged = self._three_way_merge(file_path, versions)
            return "auto_mergeable"
        except MergeConflict:
            return "manual"

    def auto_merge(self, file_path: str, staging_ids: List[str]) -> str:
        """自动合并"""
        # 实现 3-way merge 算法
        # 返回合并后的内容
        pass

    def request_manual_resolution(self, conflict: Dict) -> None:
        """请求人工解决冲突"""
        # 通知用户或触发 Agent 协商
        pass
```

---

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
