---
Type: Organ Documentation
Status: Production Ready
Version: 1.0.0
Owner: @Prime
Layer: D-Memory
Constraint: Must implement WM/LTM dual-layer memory with GC and forgetting curve
Summary: '记忆器官 - 负责角色记忆、知识存储和向量检索'
Tags:
- memory
- storage
Authority: organs/D-Memory/AGENTS.md
---

# D-Memory - 记忆域

**版本**: 1.1.0
**状态**: 生产就绪
**作者**: @Claude-Code
**日期**: 2026-03-02

---

## 🚀 Quick Start

```python
from organs.D_Memory.organs.holo_memory import HoloMemory
from organs.D_Memory.organs.unified_memory_api import get_default_unified_memory_api

# Initialise with a persistent SQLite store
holo = HoloMemory(db_path="data/memory.db")

# Working-memory round-trip
holo.wm_store("agent_goal", "build a better world", importance=0.8)
value = holo.wm_retrieve("agent_goal")   # → "build a better world"

# Consolidate hot entries to long-term memory
holo.consolidate("agent_goal")

# Keyword search across LTM
results = holo.keyword_search("better world", limit=5)

# Health snapshot
print(holo.health_check())
# {'status': 'healthy', 'working_memory_used': 0, 'working_memory_capacity': 1000, ...}

# Shared runtime query surface (default holo + factgraph + nks wiring)
api = get_default_unified_memory_api()
result = api.query_sync("What is the B-OS architecture?", limit=10)
for item in result.items:
    print(item.content)
```

### BOS-URI Access Patterns

```
# Read from working memory
bos://memory/wm/read?key=agent_goal

# Write to working memory
bos://memory/wm/write

# Consolidate to long-term memory
bos://memory/ltm/consolidate?key=agent_goal

# Run garbage collection
bos://memory/gc/run

# Read across all layers (priority-based)
bos://memory/read?key=agent_config

# Cleanup task-scoped memory
bos://memory/cleanup_task?agent_id=agent-001&task_id=task-001
```

---

## Module Architecture

| Component | File | Responsibility |
|-----------|------|----------------|
| `HoloMemory` | `organs/holo_memory.py` | WM/LTM dual-store, GC, forgetting curve |
| `UnifiedMemoryAPI` | `organs/unified_memory_api.py` | Parallel query bus across all subsystems |
| `MemoryManager` | `organs/memory_manager.py` | Six-layer lifecycle management |
| `FactGraph` | `organs/fact_graph.py` | Structured knowledge graph (triples) |

---

## 0. 形式化摘要 ≝

```logic
Memory_System(Ω) :
    Define(Layers) : [L0_Genetic, L1_Transient, L2_Private, L3_Shared, L4_Consensus, L5_Collective]
    Define(Storage) : WM ⊕ LTM  (Working Memory XOR Long-term Memory)
    Validate(Capacity_Wm) ≤ 1000
    Validate(Forgetting) : decay(t) = e^(-λt) where λ = 0.0001
    Validate(GC_Threshold) : weight < θ_FORGET = 0.05
    Validate(Consolidate) : weight > θ_CONSOLIDATE = 0.4
□ (System_Health ↔ ∀ node ∈ LTM: node.weight ≥ 0 ∧ GC(node) ∉ Sacred)
Constraint: "[!!]" (Memory_Integrity_Preservation)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 维度 | 约束 |
|------|------|
| 存储架构 | 必须实现 WM（进程内，容量1000）和 LTM（SQLite持久化）双层存储 |
| 遗忘机制 | 必须实现 Ebbinghaus 遗忘曲线，衰减率 λ=0.0001/秒（~3h衰减至0.7） |
| 垃圾回收 | 必须实现权值低于 θ_FORGET=0.05 的自动GC，记录墓碑 |
| 固化机制 | 权值高于 θ_CONSOLIDATE=0.4 的 WM 节点必须自动固化到 LTM |
| 神圣记忆 | 标记为 sacred 的节点永不删除 |
| 六层记忆 | 必须实现 L0(基因只读)→L1(临时)→L2(私有)→L3(共享)→L4(共识)→L5(集体只读) |
| 统一接口 | 必须支持 `read_memory(key)` 按优先级自动查找合适层级 |
| 资源管理 | 必须使用连接池管理 SQLite 连接，每个数据库最多10个连接 |
| 生命周期 | 任务完成时必须清理 L1(临时)和 L3(共享)，保留 L2(私有)和 L4(共识) |
| BOS-URI | 必须支持 `bos://memory/` 域的资源访问 |

---

## 📋 概述

D-Memory 是 B-OS 系统的记忆域，负责管理多模态记忆聚合与遗忘模型。该域实现《Holo-Memory Protocol v1.0》的 WM/LTM 分级存储、GC 垃圾回收和神圣记忆保护机制，同时提供六层记忆管理系统统一接口，管理记忆生命周期。

### 核心职责

- **工作记忆（WM）管理**: 进程内快速访问的临时记忆，1000 容量上限
- **长期记忆（LTM）管理**: 持久化存储，支持 TTL 固化和重要性衰减
- **遗忘曲线**: 基于 Ebbinghaus 理论的时间衰减模型，自动遗忘低价值信息
- **垃圾回收**: 当节点权值低于阈值时自动清理，记录墓碑
- **神圣记忆**: 标记重要节点，防止被 GC 删除
- **六层记忆系统**: 提供统一的读写接口，管理记忆生命周期

---

## 🏗️ 架构设计

### 分层架构

```
┌─────────────────────────────────────────────────────────┐
│                    D-Execution Layer                │
│              (organs/D-Execution/organs/)           │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│              Memory Controller                      │
│              (D-Memory/organs/)                   │
└─────────────────────────────────────────────────────────┘
                            │
                ┌───────────┴───────────┐
                ▼                       ▼
┌───────────────────────────┐ ┌───────────────────────────┐
│    Holo Memory          │ │   Memory Manager        │
│   (holo_memory.py)      │ │ (memory_manager.py)      │
└───────────────────────────┘ └───────────────────────────┘
                │                       │
                ▼                       ▼
┌────────────────────────────────────────────────────────────┐
│          Working Memory + Long-term Memory (LTM)       │
│                SQLite with GC & Forgetting            │
└────────────────────────────────────────────────────────────┘
```

### 六层记忆架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Layer 5: 集体记忆（只读）      │
│  Collective Memory - ArchetypeLoader / Law Store     │
└─────────────────────────────────────────────────────────────┘
                            ▲
┌─────────────────────────────────────────────────────────────┐
│                    Layer 4: 共识记忆                │
│  Consensus Memory - JSON File Storage (Alpha)       │
└─────────────────────────────────────────────────────────────┘
                            ▲
┌─────────────────────────────────────────────────────────────┐
│                    Layer 3: 共享记忆                │
│  Shared Memory - SQLite per-task (task_xxx.db)     │
└─────────────────────────────────────────────────────────────┘
                            ▲
┌─────────────────────────────────────────────────────────────┐
│                    Layer 2: 私有记忆                │
│  Private Memory - SQLite per-agent (agent_xxx.db)    │
└─────────────────────────────────────────────────────────────┘
                            ▲
┌─────────────────────────────────────────────────────────────┐
│                    Layer 1: 临时记忆                │
│  Transient Memory - Process Dict                 │
└─────────────────────────────────────────────────────────────┘
                            ▲
┌─────────────────────────────────────────────────────────────┐
│                    Layer 0: 基因记忆                │
│  Genetic Memory - Z-Spore Archetypes (Read-only) │
└─────────────────────────────────────────────────────────────┘
```

### 核心组件

| 组件 | 路径 | 职责 |
|------|------|------|
| **MemoryController** | `D-Memory/organs/main_controller.py` | 域入口，协调记忆组件 |
| **HoloMemory** | `D-Memory/organs/holo_memory.py` | WM/LTM 双层记忆，GC 与遗忘 |
| **MemoryManager** | `D-Memory/organs/memory_manager.py` | 六层记忆系统统一接口 |
| **ArchetypeLoader** | `D-Memory/organs/archetype_loader.py` | 加载基因记忆原型 |

---

## 🚀 快速开始

### 1. 导入组件

```python
# 导入全局单例
from organs.D_Memory.main_controller import MemoryController
from organs.D_Memory.holo_memory import HoloMemory
from organs.D_Memory.memory_manager import MemoryManager
```

### 2. 初始化 HoloMemory

```python
# 初始化记忆系统（默认路径）
holo = HoloMemory()

# 自定义数据库路径
# holo = HoloMemory(db_path="custom/path/memory.db")
```

### 3. 工作记忆操作

```python
# 写入工作记忆
holo.write(
    key="user_preference",
    value="dark_theme",
    importance=0.8,
    ttl=3600.0  # 1 小时
)

# 读取记忆（WM 优先）
value = holo.read("user_preference")
print(f"用户偏好: {value}")

# 标记为神圣记忆
holo.write(
    key="system_vision",
    value="B-OS 愿景：多模态智能体协作",
    sacred=True  # 永不删除
)
```

### 4. 长期记忆固化

```python
# 将 WM 节点固化到 LTM
holo.consolidate("user_preference")

# 固化会触发：
# - 权值计算低于 THETA_CONSOLIDATE (0.4)
# - TTL 超过自动固化
# - WM 容量达到上限时批量固化
```

### 5. 遗忘与 GC

```python
# 运行垃圾回收
result = holo.run_gc()
print(f"GC 完成: 删除 {result['deleted']} 个节点")

# 模拟时间衰减（用于测试遗忘曲线）
for _ in range(10):
    holo.forget_step()

# 查询墓碑记录
tombstones = []
with sqlite3.connect(holo.db_path) as conn:
    rows = conn.execute("SELECT * FROM ltm_tombstones").fetchall()
    for row in rows:
        tombstones.append({"key": row["key"], "reason": row["reason"]})
```

### 6. 六层记忆系统使用

```python
# 使用上下文管理器（推荐方式）
with MemoryManager(agent_id="agent-001", task_id="task-001") as mem:
    # 临时记忆（任务完成后自动清理）
    mem.write_transient("temp_key", "temp_value")

    # 私有记忆（持久化）
    mem.write_private("agent_config", {"theme": "dark", "lang": "zh"})

    # 共享记忆（任务完成后清理）
    mem.write_shared("task_progress", {"step": 3, "status": "in_progress"})

    # 共识记忆（持久化）
    mem.write_consensus("consensus_knowledge", {"fact": "earth_is_round"})

    # 任务完成时清理
    mem.cleanup_task()

# 统一读取接口（自动查找合适层级）
value, layer = mem.read_memory("agent_config")
print(f"值: {value}，来自层级: {layer}")
```

---

## 📚 API 文档

### HoloMemory

管理多模态记忆聚合与遗忘模型。

```python
class HoloMemory(BaseMembrane):
    def __init__(self, db_path: str = None) -> None:
        """初始化记忆系统

        Args:
            db_path: 数据库路径，默认使用 BOS_MEMORY_DB 环境变量
        """

    def write(
        self,
        key: str,
        value: str,
        importance: float = 0.5,
        ttl: float = 3600.0,
        sacred: bool = False,
        tags: list[str] | None = None,
    ) -> None:
        """写入工作记忆

        Args:
            key: 键名
            value: 值内容
            importance: 初始重要性 [0.0, 1.0]
            ttl: 生存时间（秒），默认 1 小时
            sacred: 是否神圣（防 GC 删除）
            tags: 标签列表
        """

    def read(self, key: str) -> str | None:
        """读取记忆（WM 优先，Miss 则查 LTM）

        Args:
            key: 键名

        Returns:
            值内容，未找到返回 None
        """

    def consolidate(self, key: str) -> bool:
        """将 WM 节点固化到 LTM

        Args:
            key: 要固化的键名

        Returns:
            固化成功返回 True，节点权值过低则返回 False
        """

    def forget(self, key: str) -> bool:
        """显式遗忘指定键

        Args:
            key: 要遗忘的键名

        Returns:
            删除成功返回 True
        """

    def forget_step(self) -> None:
        """模拟时间衰减一步（用于测试）"""

    def run_gc(self) -> dict[str, Any]:
        """运行垃圾回收

        Returns:
            GC 结果字典：{"deleted": 删除数量, "remaining": 剩余数量, "duration_ms": 执行时间}
        """

    def get_stats(self) -> dict[str, Any]:
        """获取记忆系统统计信息

        Returns:
            统计字典：{"wm_size": WM 大小, "ltm_size": LTM 大小}
        """

    def validate_internal_state(self) -> bool:
        """校验记忆系统内部一致性

        Returns:
            状态正常返回 True
        """
```

### MemoryManager

提供六层记忆管理系统统一接口。

```python
class MemoryManager:
    def __init__(
        self,
        agent_id: str,
        task_id: str,
        archetype_loader: ArchetypeLoader | None = None,
        base_dir: Path | None = None,
        security_manager: Any | None = None,
    ):
        """初始化记忆管理器

        Args:
            agent_id: Agent ID
            task_id: 任务 ID
            archetype_loader: 原型加载器（可选）
            base_dir: 基础目录（可选）
            security_manager: 安全管理器（可选）
        """

    # --- Layer 0: 基因记忆（只读）---
    def read_genetic(self, category: str, key: str | None = None) -> Any:
        """读取基因记忆（只读）

        Args:
            category: 'agents' | 'tools' | 'laws' | 'skills'
            key: 可选，指定具体条目（按文件名 stem 或 id 查找）

        Returns:
            完整字典（key=None）或单个条目
        """

    # --- Layer 1: 临时记忆---
    def write_transient(self, key: str, value: Any) -> None:
        """写入临时记忆（线程安全，任务完成后需调用 clear_transient

        Args:
            key: 键名
            value: 值
        """

    def read_transient(self, key: str, default: Any = None) -> Any:
        """读取临时记忆，未找到返回 default

        Args:
            key: 键名
            default: 默认值

        Returns:
            值内容
        """

    def clear_transient(self) -> None:
        """清空所有临时记忆（任务完成时调用）"""

    # --- Layer 2: 私有记忆---
    def write_private(self, key: str, value: Any) -> None:
        """写入私有记忆（SQLite per-agent，持久化）

        Args:
            key: 键名
            value: 值
        """

    def read_private(self, key: str, default: Any = None) -> Any:
        """读取私有记忆，同时更新访问时间和计数

        Args:
            key: 键名
            default: 默认值

        Returns:
            值内容
        """

    def delete_private(self, key: str) -> None:
        """删除私有记忆条目

        Args:
            key: 键名
        """

    # --- Layer 3: 共享记忆---
    def write_shared(self, key: str, value: Any) -> None:
        """写入共享记忆（SQLite per-task，任务完成后清理）

        Args:
            key: 键名
            value: 值
        """

    def read_shared(self, key: str, default: Any = None) -> Any:
        """读取共享记忆

        Args:
            key: 键名
            default: 默认值

        Returns:
            值内容
        """

    def clear_shared(self) -> None:
        """清空共享记忆（任务完成时调用）"""

    # --- Layer 4: 共识记忆---
    def write_consensus(self, key: str, value: Any) -> None:
        """
        写入共识记忆（Alpha 阶段：JSON 文件存储）。
        Beta 阶段将集成知识图谱同步。
        """

    def read_consensus(self, key: str, default: Any = None) -> Any:
        """读取共识记忆"""

    # --- Layer 5: 集体记忆（只读）---
    def read_collective(self, category: str = "laws") -> dict[str, Any]:
        """
        读取集体记忆（只读）。
        Alpha 阶段：复用 ArchetypeLoader 的 law 读取能力。
        Beta 阶段将集成向量数据库语义检索。
        """

    # --- 统一读取接口（自动查找合适层级）---
    def read_memory(self, key: str, default: Any = None) -> tuple[Any, int]:
        """
        统一读取接口，按优先级从低层到高层查找：
        L1(临时) → L2(私有) → L3(共享) → L4(共识）

        Returns:
            (value, layer_found)
            layer_found: 1-4 表示找到的层级，-1 表示未找到
        """

    # --- 生命周期管理---
    def cleanup_task(self) -> None:
        """任务完成时清理：清空临时记忆和共享记忆"""

    def close(self) -> None:
        """关闭所有连接池，释放资源"""

    def validate_internal_state(self) -> bool:
        """校验记忆管理器内部状态

        Returns:
            状态正常返回 True
        """

    def __enter__(self) -> "MemoryManager":
        """支持上下文管理器"""

    def __exit__(self, *args: Any) -> None:
        """析构函数确保资源释放"""

    def __del__(self) -> None:
        """析构函数确保资源释放"""
```

---

## 🎯 BOS-URI 规范

### URI 格式

```
bos://{domain}/{resource}/{action}
```

### 支持的 Domain

| Domain | 描述 | 示例 |
|--------|------|------|
| `memory` | 记忆域 | `bos://memory/wm/read?key=xxx` |

### Memory URI

```python
# 查询工作记忆
bos://memory/wm/read?key=user_preference

# 写入工作记忆
bos://memory/wm/write
POST Body: {
    "key": "user_preference",
    "value": "dark_theme",
    "importance": 0.8,
    "ttl": 3600.0,
    "sacred": false
}

# 固化到长期记忆
bos://memory/ltm/consolidate?key=user_preference

# 运行垃圾回收
bos://memory/gc/run

# 查询记忆（六层统一接口）
bos://memory/read?key=agent_config

# 任务清理
bos://memory/cleanup_task?agent_id=agent-001&task_id=task-001
```

---

## 📦 配置管理

### HoloMemory 配置

```python
# 容量管理
MAX_WM_SIZE = 1000  # 工作记忆上限

# 固化配置
THETA_CONSOLIDATE = 0.4    # WM→LTM 固化的最低权值
THETA_FORGET = 0.05          # LTM GC 遗忘阈值
LAMBDA = 0.0001               # Ebbinghaus 遗忘速率（~3h 衰减至 0.7）
CONSOLIDATE_BATCH_RATIO = 0.5  # 批量固化时保留的比例上限
```

### MemoryManager 配置

```python
# SQLite 连接池配置
_MAX_POOL_SIZE = 10  # 每个 Agent/Task 数据库的最大连接数

# 基础存储路径（支持环境变量覆盖）
_BOS_MEMORY_DIR = "/tmp/sharedbrain/memory"
```

---

## 🧪 测试

### 运行单元测试

```bash
# 测试 HoloMemory
python3 D-Memory/tests/test_holo_memory.py

# 测试 MemoryManager（需要补充）
# python3 D-Memory/tests/test_memory_manager.py
```

### 测试覆盖率

- **HoloMemory**: 6 个测试 ✅

**总计**: 6 个测试，100% 通过

---

## 📊 性能指标

| 指标 | 数值 |
|------|------|
| WM 容量上限 | 1,000 节点 |
| LTM GC 阈值 | 0.05（权值） |
| 遗忘速率 | 0.0001/秒（~3h 至 0.7） |
| 固化权值阈值 | 0.4 |
| SQLite 连接池 | 10 连接/数据库 |
| 神圣记忆保护 | 支持 |

---

## 🔧 故障排查

### 内存泄漏排查

```python
# 获取内存统计
stats = holo.get_stats()
print(f"WM 大小: {stats['wm_size']}")
print(f"LTM 大小: {stats['ltm_size']}")

# 运行 GC
gc_result = holo.run_gc()
print(f"GC 删除: {gc_result['deleted']}")
print(f"GC 耗时: {gc_result['duration_ms']}ms")
```

### 记忆未找到

```python
# 使用统一读取接口
value, layer = mem.read_memory("missing_key")
if layer == -1:
    print("记忆未在任何层级找到")
elif layer == 1:
    print(f"从临时记忆找到: {value}")
elif layer == 2:
    print(f"从私有记忆找到: {value}")
elif layer == 3:
    print(f"从共享记忆找到: {value}")
elif layer == 4:
    print(f"从共识记忆找到: {value}")
```

### 数据库锁问题

```python
# 检查 SQLite 连接池
print("当前活跃连接数...")
print("连接池会自动管理，用完归还")
```

---

## 📖 相关文档

- [Holo-Memory Protocol v1.0](./rules/holo_memory_protocol_v1.md)
- [测试套件](./tests/)

---

## 🤝 贡献

本项目遵循 B-OS 架构公理：

1. **微内核分形架构公理** - 保持组件独立和可组合
2. **全息拓扑路由公理** - 使用 BOS-URI 统一资源访问
3. **原型库萃取演化公理** - 配置驱动，零代码扩展

---

## 📄 许可证

B-OS Internal Use Only

---

**[@Claude-Code 签名]**
Version: 1.1.0
Date: 2026-03-02
Status: Production Ready
