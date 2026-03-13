---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Updated: '2026-03-14'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: Auto-generated metadata for memory-system-design.md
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
## 🧠 生物学隐喻

人类记忆系统的层次：
- 感觉记忆（<1秒）：瞬时信息
- 工作记忆（秒-分钟）：当前任务上下文
- 短期记忆（分钟-小时）：临时存储
- 长期记忆（天-年）：持久化知识
- 共享记忆（文化/语言）：群体共识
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
