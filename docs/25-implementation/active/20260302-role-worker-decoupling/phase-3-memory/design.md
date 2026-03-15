---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: 记忆系统集成 phase 设计文档 for the role-worker decoupling project.
Tags:
- implementation
- roles
- workers
- memory
- design
---

## 0. 形式化摘要 ≝

```logic
Document(RoleWorkerPhase3MemoryDesign) :
    Define(Goal)    : 描述 记忆系统集成 阶段的实现方案
    Define(Scope)   : 记忆系统集成 phase 的设计边界与依赖
□ (Phase_Artifact_Clear ↔ Readers_can_follow_the_design_boundary_and_phase_dependencies)
Constraint: "[!!] Phase design docs must stay solution-oriented and preserve phase boundaries"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务进入 记忆系统集成 阶段的 设计方案 时，参考本页。
>
> **使用时机**:
> 1. 查看 记忆系统集成 phase 的当前 设计方案时
> 2. 评审 phase 设计边界时
>
> **禁止行为**:
> - 不要把 design 文档写成泛化愿景说明

# Phase 3: 记忆系统集成 - 设计文档

## 1. 架构设计

### 1.1 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                   应用层 (Application)                   │
│              MemorySyncManager API                       │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  记忆模型层 (Model)                      │
│    Working | Episodic | Semantic | Procedural Memory    │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  同步管理层 (Sync)                       │
│         MemoryLoader + MemorySaver + Coordinator         │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  隔离安全层 (Security)                   │
│         Isolation + Encryption + IntegrityCheck          │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  优化层 (Optimization)                   │
│         Compression + Indexing + Caching                 │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  存储层 (Storage)                        │
│              SQLite: role_memory.db                      │
└─────────────────────────────────────────────────────────┘
```

### 1.2 记忆分层模型

```
工作记忆 (Working Memory)
├── 当前任务上下文
├── 活跃对话历史
└── 临时计算结果
    ↓ (重要性评分 > 阈值)
情景记忆 (Episodic Memory)
├── 历史任务记录
├── 交互事件序列
└── 时间戳标记
    ↓ (抽象提取)
语义记忆 (Semantic Memory)
├── 领域知识
├── 概念关系
└── 事实数据
    ↓ (技能固化)
程序记忆 (Procedural Memory)
├── 操作流程
├── 决策模式
└── 技能库
```

## 2. 核心组件设计

### 2.1 记忆模型

```python
from dataclasses import dataclass
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum

class MemoryType(Enum):
    """记忆类型"""
    WORKING = "working"         # 工作记忆
    EPISODIC = "episodic"       # 情景记忆
    SEMANTIC = "semantic"       # 语义记忆
    PROCEDURAL = "procedural"   # 程序记忆

class MemoryPriority(Enum):
    """记忆优先级"""
    CRITICAL = 5    # 关键记忆，永不清理
    HIGH = 4        # 高优先级
    MEDIUM = 3      # 中优先级
    LOW = 2         # 低优先级
    TEMPORARY = 1   # 临时记忆，可随时清理

@dataclass
class MemoryItem:
    """记忆项基类"""
    memory_id: str
    role_id: str
    memory_type: MemoryType
    content: Dict[str, Any]
    priority: MemoryPriority
    created_at: datetime
    accessed_at: datetime
    access_count: int
    importance_score: float  # 0-1
    tags: List[str]
    metadata: Dict[str, Any]

    def update_access(self):
        """更新访问信息"""
        self.accessed_at = datetime.now()
        self.access_count += 1

    def calculate_importance(self) -> float:
        """计算重要性分数"""
        # 基于优先级、访问频率、时间衰减
        priority_weight = self.priority.value / 5.0
        access_weight = min(self.access_count / 100, 1.0)

        # 时间衰减
        age_days = (datetime.now() - self.created_at).days
        time_decay = 1.0 / (1.0 + age_days / 30)

        return (priority_weight * 0.5 + access_weight * 0.3 + time_decay * 0.2)

@dataclass
class WorkingMemory(MemoryItem):
    """工作记忆"""
    task_context: Dict[str, Any]
    active_dialogue: List[Dict]
    temp_results: Dict[str, Any]
    ttl: int = 3600  # 生存时间（秒）

@dataclass
class EpisodicMemory(MemoryItem):
    """情景记忆"""
    event_sequence: List[Dict]
    temporal_context: Dict[str, Any]
    emotional_valence: float  # -1 到 1
    related_roles: List[str]

@dataclass
class SemanticMemory(MemoryItem):
    """语义记忆"""
    knowledge_domain: str
    concepts: List[str]
    relationships: Dict[str, List[str]]
    facts: List[Dict]

@dataclass
class ProceduralMemory(MemoryItem):
    """程序记忆"""
    skill_name: str
    procedure_steps: List[Dict]
    success_rate: float
    usage_count: int
    optimization_history: List[Dict]
```

### 2.2 记忆存储 Schema

```sql
-- 工作记忆表
CREATE TABLE working_memory (
    memory_id TEXT PRIMARY KEY,
    role_id TEXT NOT NULL,
    task_context TEXT NOT NULL,  -- JSON
    active_dialogue TEXT,         -- JSON
    temp_results TEXT,            -- JSON
    priority INTEGER NOT NULL,
    importance_score REAL NOT NULL,
    created_at REAL NOT NULL,
    accessed_at REAL NOT NULL,
    access_count INTEGER DEFAULT 0,
    ttl INTEGER DEFAULT 3600,
    tags TEXT,                    -- JSON array
    metadata TEXT,                -- JSON

    FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
);

CREATE INDEX idx_working_role ON working_memory(role_id);
CREATE INDEX idx_working_created ON working_memory(created_at);

-- 情景记忆表
CREATE TABLE episodic_memory (
    memory_id TEXT PRIMARY KEY,
    role_id TEXT NOT NULL,
    event_sequence TEXT NOT NULL,  -- JSON
    temporal_context TEXT,         -- JSON
    emotional_valence REAL,
    related_roles TEXT,            -- JSON array
    priority INTEGER NOT NULL,
    importance_score REAL NOT NULL,
    created_at REAL NOT NULL,
    accessed_at REAL NOT NULL,
    access_count INTEGER DEFAULT 0,
    tags TEXT,
    metadata TEXT,

    FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
);

CREATE INDEX idx_episodic_role ON episodic_memory(role_id);
CREATE INDEX idx_episodic_created ON episodic_memory(created_at);
CREATE INDEX idx_episodic_importance ON episodic_memory(importance_score);

-- 语义记忆表
CREATE TABLE semantic_memory (
    memory_id TEXT PRIMARY KEY,
    role_id TEXT NOT NULL,
    knowledge_domain TEXT NOT NULL,
    concepts TEXT NOT NULL,        -- JSON array
    relationships TEXT,            -- JSON
    facts TEXT,                    -- JSON array
    priority INTEGER NOT NULL,
    importance_score REAL NOT NULL,
    created_at REAL NOT NULL,
    accessed_at REAL NOT NULL,
    access_count INTEGER DEFAULT 0,
    tags TEXT,
    metadata TEXT,

    FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
);

CREATE INDEX idx_semantic_role ON semantic_memory(role_id);
CREATE INDEX idx_semantic_domain ON semantic_memory(knowledge_domain);
CREATE INDEX idx_semantic_importance ON semantic_memory(importance_score);

-- 程序记忆表
CREATE TABLE procedural_memory (
    memory_id TEXT PRIMARY KEY,
    role_id TEXT NOT NULL,
    skill_name TEXT NOT NULL,
    procedure_steps TEXT NOT NULL,  -- JSON
    success_rate REAL DEFAULT 0.0,
    usage_count INTEGER DEFAULT 0,
    optimization_history TEXT,      -- JSON
    priority INTEGER NOT NULL,
    importance_score REAL NOT NULL,
    created_at REAL NOT NULL,
    accessed_at REAL NOT NULL,
    access_count INTEGER DEFAULT 0,
    tags TEXT,
    metadata TEXT,

    FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
);

CREATE INDEX idx_procedural_role ON procedural_memory(role_id);
CREATE INDEX idx_procedural_skill ON procedural_memory(skill_name);
CREATE INDEX idx_procedural_success ON procedural_memory(success_rate);

-- 记忆关联表
CREATE TABLE memory_associations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_memory_id TEXT NOT NULL,
    to_memory_id TEXT NOT NULL,
    association_type TEXT NOT NULL,
    strength REAL DEFAULT 0.5,
    created_at REAL NOT NULL,

    UNIQUE(from_memory_id, to_memory_id, association_type)
);

CREATE INDEX idx_assoc_from ON memory_associations(from_memory_id);
CREATE INDEX idx_assoc_to ON memory_associations(to_memory_id);
```

### 2.3 记忆加载器

```python
class MemoryLoader:
    """记忆加载器"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.lazy_loading_enabled = True

    def load_core_memory(self, role_id: str) -> Dict[str, List[MemoryItem]]:
        """加载核心记忆（高优先级）"""
        core_memory = {
            'working': [],
            'episodic': [],
            'semantic': [],
            'procedural': []
        }

        # 加载高优先级工作记忆
        core_memory['working'] = self._load_working_memory(
            role_id,
            min_priority=MemoryPriority.HIGH
        )

        # 加载重要情景记忆（最近 + 高重要性）
        core_memory['episodic'] = self._load_episodic_memory(
            role_id,
            limit=50,
            min_importance=0.7
        )

        # 加载核心语义记忆
        core_memory['semantic'] = self._load_semantic_memory(
            role_id,
            min_priority=MemoryPriority.MEDIUM
        )

        # 加载常用程序记忆
        core_memory['procedural'] = self._load_procedural_memory(
            role_id,
            min_usage_count=5
        )

        return core_memory

    def load_memory_on_demand(self,
                             role_id: str,
                             memory_type: MemoryType,
                             filters: Dict) -> List[MemoryItem]:
        """按需加载记忆"""
        if memory_type == MemoryType.WORKING:
            return self._load_working_memory(role_id, **filters)
        elif memory_type == MemoryType.EPISODIC:
            return self._load_episodic_memory(role_id, **filters)
        elif memory_type == MemoryType.SEMANTIC:
            return self._load_semantic_memory(role_id, **filters)
        elif memory_type == MemoryType.PROCEDURAL:
            return self._load_procedural_memory(role_id, **filters)

        return []

    def preload_memory(self, role_id: str, context: Dict):
        """预热记忆（根据上下文预加载相关记忆）"""
        # 分析上下文，预测需要的记忆
        predicted_domains = self._predict_domains(context)
        predicted_skills = self._predict_skills(context)

        # 预加载相关语义记忆
        for domain in predicted_domains:
            self._load_semantic_memory(role_id, knowledge_domain=domain)

        # 预加载相关程序记忆
        for skill in predicted_skills:
            self._load_procedural_memory(role_id, skill_name=skill)

    def _load_working_memory(self, role_id: str, **filters) -> List[WorkingMemory]:
        """加载工作记忆"""
        # 实现数据库查询
        pass

    def _load_episodic_memory(self, role_id: str, **filters) -> List[EpisodicMemory]:
        """加载情景记忆"""
        pass

    def _load_semantic_memory(self, role_id: str, **filters) -> List[SemanticMemory]:
        """加载语义记忆"""
        pass

    def _load_procedural_memory(self, role_id: str, **filters) -> List[ProceduralMemory]:
        """加载程序记忆"""
        pass

    def _predict_domains(self, context: Dict) -> List[str]:
        """预测需要的知识域"""
        # 简单实现：从上下文提取关键词
        return context.get('domains', [])

    def _predict_skills(self, context: Dict) -> List[str]:
        """预测需要的技能"""
        return context.get('skills', [])
```

### 2.4 记忆保存器

```python
from queue import Queue
from threading import Thread

class MemorySaver:
    """记忆保存器"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.async_enabled = True
        self._save_queue = Queue()
        self._worker_thread = None

        if self.async_enabled:
            self._start_worker()

    def save_memory(self, memory_item: MemoryItem, async_save: bool = True):
        """保存记忆"""
        if async_save and self.async_enabled:
            self._save_queue.put(memory_item)
        else:
            self._save_sync(memory_item)

    def save_batch(self, memory_items: List[MemoryItem]):
        """批量保存"""
        for item in memory_items:
            self._save_queue.put(item)

    def flush(self):
        """刷新队列，确保所有记忆都已保存"""
        self._save_queue.join()

    def _start_worker(self):
        """启动后台保存线程"""
        self._worker_thread = Thread(target=self._worker_loop, daemon=True)
        self._worker_thread.start()

    def _worker_loop(self):
        """后台保存循环"""
        while True:
            try:
                memory_item = self._save_queue.get(timeout=1)
                self._save_sync(memory_item)
                self._save_queue.task_done()
            except:
                continue

    def _save_sync(self, memory_item: MemoryItem):
        """同步保存"""
        if isinstance(memory_item, WorkingMemory):
            self._save_working_memory(memory_item)
        elif isinstance(memory_item, EpisodicMemory):
            self._save_episodic_memory(memory_item)
        elif isinstance(memory_item, SemanticMemory):
            self._save_semantic_memory(memory_item)
        elif isinstance(memory_item, ProceduralMemory):
            self._save_procedural_memory(memory_item)

    def _save_working_memory(self, memory: WorkingMemory):
        """保存工作记忆"""
        # 实现数据库插入/更新
        pass

    def _save_episodic_memory(self, memory: EpisodicMemory):
        """保存情景记忆"""
        pass

    def _save_semantic_memory(self, memory: SemanticMemory):
        """保存语义记忆"""
        pass

    def _save_procedural_memory(self, memory: ProceduralMemory):
        """保存程序记忆"""
        pass
```

### 2.5 记忆同步协调器

```python
class MemorySyncManager:
    """记忆同步管理器"""

    def __init__(self, loader: MemoryLoader, saver: MemorySaver):
        self.loader = loader
        self.saver = saver
        self.sync_interval = 300  # 5分钟
        self._sync_thread = None

    def on_role_assume(self, role_id: str, context: Optional[Dict] = None) -> Dict:
        """角色登录时加载记忆"""
        # 1. 加载核心记忆
        core_memory = self.loader.load_core_memory(role_id)

        # 2. 预热相关记忆
        if context:
            self.loader.preload_memory(role_id, context)

        # 3. 启动定期同步
        self._start_periodic_sync(role_id)

        return core_memory

    def on_role_release(self, role_id: str, memory_state: Dict) -> bool:
        """角色登出时保存记忆"""
        # 1. 停止定期同步
        self._stop_periodic_sync()

        # 2. 保存所有记忆
        for memory_type, memories in memory_state.items():
            for memory in memories:
                self.saver.save_memory(memory, async_save=False)

        # 3. 刷新保存队列
        self.saver.flush()

        return True

    def sync_incremental(self, role_id: str, changed_memories: List[MemoryItem]):
        """增量同步"""
        for memory in changed_memories:
            self.saver.save_memory(memory, async_save=True)

    def resolve_conflict(self,
                        local_memory: MemoryItem,
                        remote_memory: MemoryItem) -> MemoryItem:
        """解决冲突"""
        # 简单策略：选择最新的
        if local_memory.accessed_at > remote_memory.accessed_at:
            return local_memory
        else:
            return remote_memory

    def _start_periodic_sync(self, role_id: str):
        """启动定期同步"""
        # 实现定期同步逻辑
        pass

    def _stop_periodic_sync(self):
        """停止定期同步"""
        pass
```

### 2.6 记忆隔离与安全

```python
import hashlib
from cryptography.fernet import Fernet

class MemoryIsolation:
    """记忆隔离"""

    def __init__(self):
        self.isolation_enabled = True

    def check_access(self, role_id: str, memory_item: MemoryItem) -> bool:
        """检查访问权限"""
        # 只能访问自己的记忆
        return memory_item.role_id == role_id

    def filter_memories(self,
                       role_id: str,
                       memories: List[MemoryItem]) -> List[MemoryItem]:
        """过滤记忆（只返回有权限的）"""
        return [m for m in memories if self.check_access(role_id, m)]

class MemoryEncryption:
    """记忆加密"""

    def __init__(self, encryption_key: Optional[bytes] = None):
        self.encryption_key = encryption_key or Fernet.generate_key()
        self.cipher = Fernet(self.encryption_key)

    def encrypt_content(self, content: Dict) -> bytes:
        """加密内容"""
        import json
        json_str = json.dumps(content)
        return self.cipher.encrypt(json_str.encode())

    def decrypt_content(self, encrypted: bytes) -> Dict:
        """解密内容"""
        import json
        decrypted = self.cipher.decrypt(encrypted)
        return json.loads(decrypted.decode())

class MemoryIntegrityChecker:
    """记忆完整性检查"""

    def calculate_checksum(self, memory_item: MemoryItem) -> str:
        """计算校验和"""
        import json
        content_str = json.dumps(memory_item.content, sort_keys=True)
        return hashlib.sha256(content_str.encode()).hexdigest()

    def verify_integrity(self, memory_item: MemoryItem, expected_checksum: str) -> bool:
        """验证完整性"""
        actual_checksum = self.calculate_checksum(memory_item)
        return actual_checksum == expected_checksum

    def repair_memory(self, memory_item: MemoryItem) -> Optional[MemoryItem]:
        """修复损坏的记忆"""
        # 尝试从备份恢复
        # 实现修复逻辑
        return None
```

### 2.7 记忆优化

```python
import zlib

class MemoryCompressor:
    """记忆压缩器"""

    def compress_memory(self, memory_item: MemoryItem) -> MemoryItem:
        """压缩记忆"""
        import json

        # 序列化内容
        content_str = json.dumps(memory_item.content)

        # 压缩
        compressed = zlib.compress(content_str.encode())

        # 如果压缩后更小，则使用压缩版本
        if len(compressed) < len(content_str):
            memory_item.metadata['compressed'] = True
            memory_item.metadata['original_size'] = len(content_str)
            memory_item.content = {'_compressed': compressed.hex()}

        return memory_item

    def decompress_memory(self, memory_item: MemoryItem) -> MemoryItem:
        """解压缩记忆"""
        import json

        if memory_item.metadata.get('compressed'):
            compressed_hex = memory_item.content['_compressed']
            compressed = bytes.fromhex(compressed_hex)
            decompressed = zlib.decompress(compressed)
            memory_item.content = json.loads(decompressed.decode())
            memory_item.metadata['compressed'] = False

        return memory_item

class MemoryCache:
    """记忆缓存"""

    def __init__(self, max_size: int = 1000):
        self.max_size = max_size
        self._cache: Dict[str, MemoryItem] = {}
        self._access_order: List[str] = []

    def get(self, memory_id: str) -> Optional[MemoryItem]:
        """获取缓存"""
        if memory_id in self._cache:
            # 更新访问顺序
            self._access_order.remove(memory_id)
            self._access_order.append(memory_id)
            return self._cache[memory_id]
        return None

    def put(self, memory_item: MemoryItem):
        """放入缓存"""
        if len(self._cache) >= self.max_size:
            # 移除最久未使用的
            oldest = self._access_order.pop(0)
            del self._cache[oldest]

        self._cache[memory_item.memory_id] = memory_item
        self._access_order.append(memory_item.memory_id)

    def invalidate(self, memory_id: str):
        """使缓存失效"""
        if memory_id in self._cache:
            del self._cache[memory_id]
            self._access_order.remove(memory_id)
```

## 3. 与现有系统集成

### 3.1 HoloMemory 适配器

```python
class HoloMemoryAdapter:
    """HoloMemory 适配器"""

    def __init__(self, memory_sync_manager: MemorySyncManager):
        self.sync_manager = sync_manager

    def adapt_to_role_memory(self, holo_memory_data: Dict) -> List[MemoryItem]:
        """将 HoloMemory 数据转换为角色记忆"""
        memories = []

        # 转换工作记忆
        if 'working' in holo_memory_data:
            working = self._convert_working_memory(holo_memory_data['working'])
            memories.extend(working)

        # 转换其他类型记忆
        # ...

        return memories

    def _convert_working_memory(self, data: Dict) -> List[WorkingMemory]:
        """转换工作记忆"""
        # 实现转换逻辑
        pass
```

## 4. 性能指标

| 指标 | 目标值 | 测量方法 |
|------|--------|----------|
| 核心记忆加载 | < 500ms | 性能测试 |
| 完整记忆加载 | < 2s | 性能测试 |
| 记忆保存 | < 100ms | 性能测试 |
| 记忆检索 | < 100ms | 性能测试 |
| 记忆缓存命中率 | > 70% | 统计数据 |
| 记忆压缩率 | > 50% | 实际测量 |

---

**文档版本**：v1.0
**创建日期**：2026-03-02
**作者**：克里斯 (Chris)
