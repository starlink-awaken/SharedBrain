---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for memory-system-design.md'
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



# 记忆管理系统详细设计

**版本**: 1.0.0
**作者**: @Kiro
**日期**: 2026-03-02
**状态**: 详细设计，待审批

---

## 📋 概述

本文档详细描述 SharedBrain 的六层记忆管理系统，包括基因记忆、临时记忆、私有记忆、共享记忆、共识记忆和集体记忆的设计与实现。

---

## 🧠 生物学隐喻

人类记忆系统的层次：
- 感觉记忆（<1秒）：瞬时信息
- 工作记忆（秒-分钟）：当前任务上下文
- 短期记忆（分钟-小时）：临时存储
- 长期记忆（天-年）：持久化知识
- 共享记忆（文化/语言）：群体共识

---

## 📊 SharedBrain 的六层记忆

| 记忆类型 | 生命周期 | 可见性 | 存储位置 | 用途 |
|---------|---------|--------|---------|------|
| **基因记忆** | 永久（进化） | 所有 Agents | Archetypes | 先天能力 |
| **临时记忆** | 任务执行期间 | 单个 Agent | 进程内存 | 执行上下文 |
| **私有记忆** | Agent 生命周期 | 单个 Agent | Agent DB | 个人经验 |
| **共享记忆** | 任务生命周期 | 任务内 Agents | 任务 DB | 协作空间 |
| **共识记忆** | 永久 | 所有 Agents | D-Memory (多模态) | 验证知识 |
| **集体记忆** | 永久 | 所有 Agents | L2 规则 (多模态) | 系统公理 |

---

## 🧬 记忆层次详解

### 0. 基因记忆 (Genetic Memory)

**特征**：
- 存储：`nucleus/Z-Spore/archetypes/` (YAML 配置文件)
- 生命周期：永久，通过 D-Genesis 演化
- 可见性：所有 Agents（只读，除非通过 RFC）

**用途**：
- Agent 的先天能力和原型定义
- 工具的基础配置和接口
- 系统的"DNA"，定义了 Agent 的"物种特征"

**生物学隐喻**：
- 对应生物的基因组（Genome）
- 不是后天学习的，而是"与生俱来"的
- 通过 D-Genesis 的"自然选择"演化

**示例**：
```yaml
# nucleus/Z-Spore/archetypes/workers/cli_agents.yaml
- id: kiro-cli
  name: Kiro CLI Agent
  type: worker
  capabilities:
    - code_generation
    - file_manipulation
    - shell_execution
  constraints:
    max_file_size: 10MB
    allowed_operations: [read, write, execute]
  personality:
    style: concise
    tone: professional
```

**访问方式**：
```python
from archetypes import ArchetypeLoader

# 加载 Agent 原型（基因记忆）
archetype = ArchetypeLoader.load("kiro-cli")
capabilities = archetype.get("capabilities")
```

**演化机制**：
- 成功的 Agent 行为模式 → 提炼为新的 Archetype
- 通过 RFC 流程审批
- 由 D-Genesis 域管理演化

---

### 1. 临时记忆 (Transient Memory)

**特征**：
- 存储：Python 字典或进程内存
- 生命周期：任务开始到结束
- 清理：任务完成后自动清除

**用途**：
- 执行过程中的临时变量
- 中间计算结果
- 上下文状态

**示例**：
```python
# Agent 执行过程中
transient_memory = {
    "current_file": "main.py",
    "line_number": 42,
    "temp_result": [1, 2, 3]
}
# 任务完成后自动清除
```

---

### 2. 私有记忆 (Private Memory)

**特征**：
- 存储：`/tmp/sharedbrain/memory/{agent_id}.db` (SQLite)
- 生命周期：Agent 启动到停止
- 可见性：只有该 Agent 可访问

**用途**：
- Agent 的个人经验和偏好
- 历史任务执行记录
- 学习到的模式

**Schema**：
```sql
CREATE TABLE private_memory (
    key TEXT PRIMARY KEY,
    value TEXT,  -- JSON
    created_at REAL,
    accessed_at REAL,
    access_count INTEGER
);
```

---

### 3. 共享记忆 (Shared Memory)

**特征**：
- 存储：`/tmp/sharedbrain/memory/task_{task_id}.db` (SQLite)
- 生命周期：任务开始到结束
- 可见性：参与该任务的所有 Agents

**用途**：
- Agent 间的协作信息交换
- 中间结果共享
- 任务状态同步

**Schema**：
```sql
CREATE TABLE shared_memory (
    key TEXT PRIMARY KEY,
    value TEXT,  -- JSON
    writer_agent TEXT,
    created_at REAL,
    updated_at REAL
);
```

---

### 4. 共识记忆 (Consensus Memory) - 多模态存储

**特征**：
- 存储：D-Memory 域（多模态：文件/关系DB + 知识图谱 + 向量数据库）
- 生命周期：永久
- 可见性：所有 Agents（只读）

**用途**：
- 经过验证的知识
- 成功的执行模式
- 最佳实践

**写入条件**：
- 必须经过审计
- 需要提供证明（proof）
- 由 MetabolicMonitor 触发

**多模态存储架构**：

```
共识记忆 (Consensus Memory)
├─ 主存储 (Primary Storage) - 单一真相源
│  ├─ 文件系统 (Markdown, YAML)
│  └─ 关系数据库 (SQLite)
│
├─ 知识图谱 (Knowledge Graph) - 语义关系索引
│  ├─ 节点类型: Concept, Rule, Experience, Pattern
│  └─ 关系类型: DEPENDS_ON, HAS_CAPABILITY, INHERITS_FROM, APPLIES_TO
│
└─ 向量数据库 (Vector Store) - 语义检索索引
   ├─ 任务意图向量
   ├─ 执行经验向量
   └─ 规则内容向量
```

**为什么需要多模态？**

| 存储方式 | 优势 | 劣势 | 适用场景 |
|---------|------|------|---------|
| 文件/关系DB | 结构化，易查询 | 难以表达复杂关系 | 精确查询 |
| 知识图谱 | 语义关系，可推理 | 构建成本高 | 关系探索 |
| 向量数据库 | 语义相似搜索 | 不可解释 | 模糊检索 |

**知识图谱设计**：

```python
# 节点类型
class NodeType(Enum):
    CONCEPT = "concept"        # 概念（如 "任务分解"）
    RULE = "rule"              # 规则（如 "Rule-R"）
    EXPERIENCE = "experience"  # 经验（如 "成功的代码审查"）
    PATTERN = "pattern"        # 模式（如 "重试策略"）

# 关系类型
class RelationType(Enum):
    DEPENDS_ON = "depends_on"           # A 依赖 B
    HAS_CAPABILITY = "has_capability"   # Agent 具有能力
    INHERITS_FROM = "inherits_from"     # 继承关系
    APPLIES_TO = "applies_to"           # 规则适用于场景
    SIMILAR_TO = "similar_to"           # 相似关系
```

**向量数据库设计**：

```python
# 向量化内容
class VectorContent:
    # 任务意图
    task_intent: str  # "实现用户认证功能"
    intent_vector: List[float]  # 768 维向量

    # 执行经验
    execution_experience: Dict  # {"task": "...", "result": "...", "lessons": "..."}
    experience_vector: List[float]

    # 规则内容
    rule_content: str  # Rule-R 的完整描述
    rule_vector: List[float]
```

**同步机制（事件驱动）**：

```python
class ConsensusMemorySynchronizer:
    """共识记忆同步器 - 保持三种存储的一致性"""

    def on_primary_update(self, event: UpdateEvent):
        """主存储更新时触发"""
        # 1. 更新知识图谱
        self._update_knowledge_graph(event)

        # 2. 更新向量数据库
        self._update_vector_store(event)
```

---

### 5. 集体记忆 (Collective Memory) - 多模态存储

**特征**：
- 存储：L2 规则文件（多模态：Markdown + 知识图谱 + 向量数据库）
- 生命周期：永久
- 可见性：所有 Agents（只读）

**用途**：
- 系统公理和规则
- 协调协议
- 物理法则

**更新方式**：
- 只能通过 RFC 流程
- 需要 @Prime 审批

---

## 🔄 记忆层次总结

**六层记忆的生命周期流**：

```
基因记忆 (Genetic) ─────────────────────────────────┐
  ↓ 加载原型                                        │
临时记忆 (Transient) ──→ 清理                       │
  ↓ 沉淀                                            │ 演化
私有记忆 (Private) ──→ Agent 停止时清理              │ (D-Genesis)
  ↓ 共享                                            │
共享记忆 (Shared) ──→ 任务完成时清理                 │
  ↓ 审计通过                                        │
共识记忆 (Consensus) ──→ 永久保存 ──→ 提炼规则 ──────┤
  ↓ RFC 流程                                        │
集体记忆 (Collective) ──→ 永久保存 ──────────────────┘
```

---

## 💻 MemoryManager 实现

```python
class MemoryManager(BaseMembrane):
    """记忆管理器 - 六层记忆的统一接口"""

    def __init__(self):
        super().__init__(metadata_path="D-Execution/organs/memory_manager.py")
        self.transient_stores = {}  # {agent_id: dict}
        self.private_dbs = {}  # {agent_id: sqlite_connection}
        self.shared_dbs = {}  # {task_id: sqlite_connection}

        # 多模态存储组件
        self.knowledge_graph = KnowledgeGraphManager()
        self.vector_store = VectorStoreManager()

    # === 基因记忆接口 ===

    def read_genetic(self, agent_id: str) -> Dict:
        """读取基因记忆（Agent 原型）"""
        from archetypes import ArchetypeLoader
        return ArchetypeLoader.load(agent_id)

    # === 写入接口 ===

    def write_transient(self, agent_id: str, key: str, value: Any) -> None:
        """写入临时记忆"""
        if agent_id not in self.transient_stores:
            self.transient_stores[agent_id] = {}
        self.transient_stores[agent_id][key] = value

    def write_private(self, agent_id: str, key: str, value: Any) -> None:
        """写入私有记忆"""
        db = self._get_private_db(agent_id)
        db.execute(
            "INSERT OR REPLACE INTO private_memory VALUES (?, ?, ?, ?, ?)",
            (key, json.dumps(value), time.time(), time.time(), 1)
        )
        db.commit()

    def write_shared(self, task_id: str, key: str, value: Any,
                    writer_agent: str) -> None:
        """写入共享记忆"""
        db = self._get_shared_db(task_id)
        db.execute(
            "INSERT OR REPLACE INTO shared_memory VALUES (?, ?, ?, ?, ?)",
            (key, json.dumps(value), writer_agent, time.time(), time.time())
        )
        db.commit()

    def write_consensus(self, key: str, value: Any, proof: Dict,
                       use_multimodal: bool = True) -> None:
        """写入共识记忆（需要审计证明，支持多模态）"""
        # 验证 proof
        if not self._verify_proof(proof):
            raise ValueError("Invalid proof for consensus memory")

        # 1. 写入主存储（D-Memory）
        from memory_ledger import MemoryLedger
        MemoryLedger.record_consensus(key, value, proof)

        # 2. 如果启用多模态，同步到知识图谱和向量数据库
        if use_multimodal:
            self._sync_to_knowledge_graph(key, value, "consensus")
            self._sync_to_vector_store(key, value, "consensus")

    # === 读取接口（增强版，支持多模态） ===

    def read_memory(self, agent_id: str, task_id: Optional[str],
                   key: str, mode: str = "auto") -> Optional[Any]:
        """
        读取记忆（自动查找合适的层级）

        mode:
            - "auto": 自动选择（默认）
            - "exact": 精确查询
            - "semantic": 语义检索
            - "graph": 关系探索
        """
        # 1. 尝试临时记忆
        if agent_id in self.transient_stores:
            if key in self.transient_stores[agent_id]:
                return self.transient_stores[agent_id][key]

        # 2. 尝试共享记忆（如果有 task_id）
        if task_id:
            db = self._get_shared_db(task_id)
            result = db.execute(
                "SELECT value FROM shared_memory WHERE key = ?", (key,)
            ).fetchone()
            if result:
                return json.loads(result[0])

        # 3. 尝试私有记忆
        db = self._get_private_db(agent_id)
        result = db.execute(
            "SELECT value FROM private_memory WHERE key = ?", (key,)
        ).fetchone()
        if result:
            return json.loads(result[0])

        # 4. 尝试共识记忆（支持多模态）
        if mode == "semantic":
            # 语义检索
            return self.vector_store.search(key, top_k=5)
        elif mode == "graph":
            # 关系探索
            return self.knowledge_graph.query_neighbors(key)
        else:
            # 精确查询
            from memory_ledger import MemoryLedger
            return MemoryLedger.query_consensus(key)

    # === 清理接口 ===

    def clear_transient(self, agent_id: str) -> None:
        """清理临时记忆"""
        if agent_id in self.transient_stores:
            del self.transient_stores[agent_id]

    def clear_shared(self, task_id: str) -> None:
        """清理共享记忆"""
        if task_id in self.shared_dbs:
            self.shared_dbs[task_id].close()
            os.remove(f"/tmp/sharedbrain/memory/task_{task_id}.db")
            del self.shared_dbs[task_id]
```

---

## 🔧 多模态存储辅助类

### KnowledgeGraphManager

```python
class KnowledgeGraphManager:
    """知识图谱管理器 - 封装 MCP Knowledge Graph 工具"""

    def __init__(self):
        # 使用现有的 MCP Knowledge Graph 工具
        from mcp_knowledge_graph import (
            create_entities as mcp_create_entities,
            create_relations as mcp_create_relations,
            search_nodes as mcp_search_nodes,
            open_nodes as mcp_open_nodes
        )
        self.mcp_create_entities = mcp_create_entities
        self.mcp_create_relations = mcp_create_relations
        self.mcp_search_nodes = mcp_search_nodes
        self.mcp_open_nodes = mcp_open_nodes

    def create_entity(self, name: str, entity_type: str,
                     observations: List[str]) -> None:
        """创建实体节点"""
        self.mcp_create_entities([{
            "name": name,
            "entityType": entity_type,
            "observations": observations
        }])

    def create_relation(self, from_entity: str, to_entity: str,
                       relation_type: str) -> None:
        """创建关系"""
        self.mcp_create_relations([{
            "from": from_entity,
            "to": to_entity,
            "relationType": relation_type
        }])

    def query_neighbors(self, entity_name: str,
                       relation_type: Optional[str] = None) -> Dict:
        """查询邻居节点"""
        result = self.mcp_open_nodes([entity_name])

        if relation_type and result:
            filtered_relations = [
                r for r in result.get("relations", [])
                if r.get("type") == relation_type
            ]
            result["relations"] = filtered_relations

        return result

    def search(self, query: str) -> List[Dict]:
        """语义搜索节点"""
        return self.mcp_search_nodes(query)
```

### VectorStoreManager

```python
class VectorStoreManager:
    """向量数据库管理器 - 使用 ChromaDB 或 FAISS"""

    def __init__(self, storage_path: str = "/tmp/sharedbrain/vectors/"):
        self.storage_path = storage_path
        os.makedirs(storage_path, exist_ok=True)

        # 初始化向量数据库（使用 ChromaDB）
        try:
            import chromadb
            self.client = chromadb.PersistentClient(path=storage_path)
            self.collection = self.client.get_or_create_collection(
                name="sharedbrain_memory",
                metadata={"description": "SharedBrain consensus and collective memory"}
            )
            self.backend = "chromadb"
        except ImportError:
            # 降级到简单的内存存储
            self.vectors = {}
            self.backend = "memory"
            print("⚠️  ChromaDB not available, using in-memory storage")

    def embed(self, text: str) -> List[float]:
        """文本向量化"""
        try:
            from sentence_transformers import SentenceTransformer
            if not hasattr(self, 'model'):
                self.model = SentenceTransformer('all-MiniLM-L6-v2')
            return self.model.encode(text).tolist()
        except ImportError:
            # 降级到简单的哈希向量（仅用于演示）
            import hashlib
            hash_obj = hashlib.sha256(text.encode())
            hash_bytes = hash_obj.digest()
            vector = [float(b) / 255.0 for b in hash_bytes]
            vector = vector * (768 // len(vector) + 1)
            return vector[:768]

    def add(self, id: str, vector: List[float], metadata: Dict) -> None:
        """添加向量"""
        if self.backend == "chromadb":
            self.collection.add(
                ids=[id],
                embeddings=[vector],
                metadatas=[metadata]
            )
        else:
            self.vectors[id] = {
                "vector": vector,
                "metadata": metadata
            }

    def search(self, query: str, top_k: int = 5,
              filter_metadata: Optional[Dict] = None) -> List[Dict]:
        """语义检索"""
        query_vector = self.embed(query)

        if self.backend == "chromadb":
            results = self.collection.query(
                query_embeddings=[query_vector],
                n_results=top_k,
                where=filter_metadata
            )

            formatted_results = []
            for i in range(len(results['ids'][0])):
                formatted_results.append({
                    "id": results['ids'][0][i],
                    "distance": results['distances'][0][i],
                    "metadata": results['metadatas'][0][i]
                })
            return formatted_results
        else:
            # 简单的余弦相似度搜索
            import numpy as np

            similarities = []
            for id, data in self.vectors.items():
                if filter_metadata:
                    match = all(
                        data["metadata"].get(k) == v
                        for k, v in filter_metadata.items()
                    )
                    if not match:
                        continue

                vec = np.array(data["vector"])
                query_vec = np.array(query_vector)
                similarity = np.dot(vec, query_vec) / (
                    np.linalg.norm(vec) * np.linalg.norm(query_vec)
                )
                similarities.append({
                    "id": id,
                    "similarity": float(similarity),
                    "metadata": data["metadata"]
                })

            similarities.sort(key=lambda x: x["similarity"], reverse=True)
            return similarities[:top_k]
```

---

**[Kiro 签名]**
文档创建日期: 2026-03-02
版本: 1.0.0
状态: 待审批
