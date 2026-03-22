# CognitiveCell API 文档

**SharedBrain B-OS** | **版本**: 2.0.0 | **更新日期**: 2026-03-22

---

## 概述

CognitiveCell API 是 SharedBrain B-OS 的核心认知接口，实现了 K-P-B（知识-模式-行为）三元认知细胞模型。该API支持认知细胞的创建、查询、学习和同步，为构建智能系统提供基础能力。

---

## 架构概述

### 认知细胞三元模型

```mermaid
graph LR
    K[Knowledge 知识向量] --> |语义关系| P[Pattern 模式矩阵]
    P --> |行为序列| B[Behavior 行为张量]
    B --> |经验反馈| K
```

### 核心组件

| 组件 | 路径 | 层级 | 功能 |
|------|------|------|------|
| CognitiveCellCoordinator | organs/D-Memory/organs/cell_coordinator.py | L3 | 三元缓存协调 |
| LessonCache | organs/D-Excretion/organs/lesson_cache.py | L3 | L2教训缓存 |
| EgoEngine | organs/D-Genesis/organs/ego_engine.py | L3 | op1未来回望集成 |
| LifecycleOrchestrator | organs/D-Genesis/organs/lifecycle_orchestrator.py | L3 | op4闭环验证集成 |
| SemanticSearch | organs/D-Memory/organs/nks/semantic_search.py | L3 | op7知识优先集成 |

---

## 快速开始

### 基本使用

```python
from organs.D_Memory.organs.cell_coordinator import CognitiveCellCoordinator

# 初始化认知细胞协调器
coordinator = CognitiveCellCoordinator()

# 创建认知细胞
cell = coordinator.create_cognitive_cell(
    knowledge={"type": "entity", "category": "person"},
    pattern=[[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]],
    behavior=[{"action": "greet", "timestamp": time.time()}]
)

# 查询认知细胞
result = coordinator.query_with_lessons(
    cell_id=cell.cell_id,
    query_type="semantic"
)
```

---

## API 参考

### CognitiveCellCoordinator

主要的认知细胞协调器，管理三元缓存系统和认知操作。

#### 初始化

```python
class CognitiveCellCoordinator(BaseMembrane):
    def __init__(self, config: Optional[Dict] = None) -> None:
        """
        初始化认知细胞协调器

        Args:
            config: 配置字典，可选
        """
```

#### 核心方法

##### `create_cognitive_cell()`

创建一个新的认知细胞。

```python
def create_cognitive_cell(
    knowledge: Dict[str, Any],
    pattern: List[List[float]],
    behavior: List[Dict[str, Any]]
) -> "CognitiveCell":
    """
    创建认知细胞

    Args:
        knowledge: 知识向量 (语义)
        pattern: 模式矩阵 (结构)
        behavior: 行为序列 (动作)

    Returns:
        CognitiveCell: 创建的认知细胞实例
    """
```

##### `query_with_lessons()`

使用教训缓存进行智能查询。

```python
def query_with_lessons(
    cell_id: str,
    query_type: str = "semantic",
    context: Optional[Dict] = None,
    use_cache: bool = True
) -> QueryResult:
    """
    使用教训缓存进行查询

    Args:
        cell_id: 认知细胞ID
        query_type: 查询类型 ("semantic", "pattern", "behavior")
        context: 查询上下文
        use_cache: 是否使用缓存

    Returns:
        QueryResult: 查询结果包含缓存命中状态
    """
```

##### `coordinate_cognitive_loop()`

协调认知循环操作。

```python
def coordinate_cognitive_loop(
    cell_id: str,
    operation: str,
    params: Dict[str, Any]
) -> Dict[str, Any]:
    """
    协调认知循环操作

    Args:
        cell_id: 认知细胞ID
        operation: 操作类型 ("learn", "adapt", "optimize")
        params: 操作参数

    Returns:
        Dict: 操作结果
    """
```

### LessonCache

L2经验教训缓存层，存储和管理认知循环提取的经验教训。

#### 基本使用

```python
from organs.D_Excretion.organs.lesson_cache import LessonCache

# 初始化教训缓存
cache = LessonCache(default_ttl=30 * 24 * 3600)  # 30天

# 存储教训
lesson = {
    "cell_id": "cell_123",
    "operation": "learn",
    "result": "success",
    "timestamp": time.time(),
    "metadata": {"confidence": 0.95}
}

key = cache.store_lesson(lesson, ttl=7 * 24 * 3600)  # 7天

# 检索教训
lessons = cache.retrieve_lessons(cell_id="cell_123")
```

### EgoEngine

op1未来回望集成，实现自主探索和经验积累。

#### 核心功能

```python
from organs.D_Genesis.organs.ego_engine import EgoEngine

# 初始化Ego引擎
ego = EgoEngine()

# 检查 boredom 状态
state = ego._sense_state()
if state.get("is_bored", False):
    print("触发自主探索")

# 执行探索
direction = ego._select_exploration_direction()
result = ego._execute_exploration(direction)

# 触发多巴胺机制
if result.success:
    ego._trigger_dopamine(duration=300)
```

### LifecycleOrchestrator

op4闭环验证集成，实现认知验证和反馈循环。

#### 核心功能

```python
from organs.D_Genesis.organs.lifecycle_orchestrator import LifecycleOrchestrator

# 初始化生命周期协调器
lifecycle = LifecycleOrchestrator()

# 执行验证循环
result = lifecycle.execute_validation_cycle(
    cell_id="cell_123",
    validation_params={"threshold": 0.8}
)

# 更新认知细胞
if result.validation_passed:
    lifecycle.update_cognitive_cell(cell_id, improvements)
```

### SemanticSearch

op7知识优先集成，提供高效的语义检索能力。

#### 核心功能

```python
from organs.D_Memory.organs.nks.semantic_search import SemanticSearch

# 初始化语义搜索
semantic = SemanticSearch()

# 执行语义搜索
results = semantic.search(
    query="人工智能",
    limit=10,
    filters=["type:entity", "category:technology"]
)

# 使用嵌入缓存
similar = semantic.find_similar_entities(
    entity_id="entity_123",
    threshold=0.8
)
```

---

## 配置参数

### 认知细胞协调器配置

```python
config = {
    "cache": {
        "l1_ttl": 300,              # L1缓存TTL (秒)
        "l1_capacity": 1000,        # L1缓存容量
        "l2_ttl": 86400,            # L2缓存TTL (秒)
        "l2_capacity": 500,         # L2缓存容量
        "enable_triple_cache": True # 启用三重缓存
    },
    "cognitive": {
        "max_iterations": 100,      # 最大迭代次数
        "learning_rate": 0.01,      # 学习率
        "confidence_threshold": 0.8 # 置信度阈值
    }
}
```

### 教训缓存配置

```python
config = {
    "default_ttl": 2592000,      # 默认TTL (30天)
    "cleanup_interval": 3600,     # 清理间隔 (秒)
    "max_size": 10000,           # 最大条目数
    "enable_archive": True       # 启用归档管理
}
```

### Ego引擎配置

```python
config = {
    "boredom_threshold": 3600.0,   # 无聊阈值 (秒)
    "max_consecutive_success": 5,   # 最大连续成功次数
    "dopamine_duration": 300,      # 多巴胺持续时间 (秒)
    "exploration_history_limit": 20 # 探索历史限制
}
```

---

## 示例用例

### 示例1: 创建和使用认知细胞

```python
from organs.D_Memory.organs.cell_coordinator import CognitiveCellCoordinator

# 初始化协调器
coordinator = CognitiveCellCoordinator()

# 创建认知细胞
cell = coordinator.create_cognitive_cell(
    knowledge={
        "type": "user",
        "name": "Alice",
        "preferences": ["music", "reading"]
    },
    pattern=[[0.8, 0.2], [0.3, 0.7]],  # 兴趣模式
    behavior=[
        {"action": "login", "timestamp": time.time()},
        {"action": "search", "query": "books", "timestamp": time.time() + 100}
    ]
)

# 使用教训缓存查询
result = coordinator.query_with_lessons(
    cell_id=cell.cell_id,
    query_type="semantic",
    context={"user_id": "Alice", "action": "recommend"}
)

print(f"查询结果: {result}")
print(f"缓存命中: {result.cache_hit}")
```

### 示例2: 自主探索和学习

```python
from organs.D_Genesis.organs.ego_engine import EgoEngine
from organs.D_Genesis.organs.lifecycle_orchestrator import LifecycleOrchestrator

# 初始化引擎
ego = EgoEngine()
lifecycle = LifecycleOrchestrator()

# 执行探索循环
while True:
    state = ego._sense_state()

    if state.get("is_bored", False):
        print("系统无聊，开始探索...")

        # 选择探索方向
        direction = ego._select_exploration_direction()
        print(f"探索方向: {direction}")

        # 执行探索
        exploration_result = ego._execute_exploration(direction)

        # 验证结果
        validation_result = lifecycle.execute_validation_cycle(
            cell_id="system_cell",
            validation_params={
                "operation": "explore",
                "direction": direction,
                "result": exploration_result
            }
        )

        # 记录经验
        if validation_result.validation_passed:
            ego._trigger_dopamine(duration=300)
            print("探索成功，多巴胺激活")
```

### 示例3: 语义搜索和知识管理

```python
from organs.D_Memory.organs.nks.semantic_search import SemanticSearch

# 初始化语义搜索
semantic = SemanticSearch()

# 搜索相关内容
results = semantic.search(
    query="机器学习算法",
    limit=5,
    filters=[
        "type:article",
        "category:technology"
    ]
)

# 查看相似实体
similar = semantic.find_similar_entities(
    entity_id="ml_algorithm_entity_1",
    threshold=0.75
)

# 使用批量编码优化
batch_results = semantic.batch_encode([
    "深度学习",
    "神经网络",
    "自然语言处理"
])
```

---

## 性能监控

### 关键指标

```python
# 认知细胞指标
coordinator.get_metrics()

# 教训缓存指标
cache.get_metrics()

# Ego引擎指标
ego.get_metrics()
```

### Prometheus 指标

#### 认知细胞相关
```python
# 认知细胞协调器指标
cognitive_cell_total_count               # 认知细胞总数
cognitive_cell_query_duration_seconds     # 查询持续时间
cognitive_cell_cache_hit_rate             # 缓存命中率

# 教训缓存指标
lesson_cache_total_entries               # 教训缓存条目数
lesson_cache_ttl_expirations             # TTL过期事件
lesson_cache_storage_bytes               # 存储字节数

# Ego引擎指标
ego_boredom_state                        # 无聊状态 (0/1)
ego_exploration_count                    # 探索次数
ego_dopamine_active                      # 多巴胺激活状态
ego_consecutive_success_count            # 连续成功次数
```

### Grafana 仪表板

导入 `monitoring/grafana/dashboards/cognitive-cell.json`：

- 认知细胞分布图
- 缓存命中率趋势
- 探索活动时间线
- 多巴胺事件分布
- 系统性能指标

---

## 错误处理

### 常见异常

```python
# 认知细胞不存在
CognitiveCellNotFound: "Cell not found"

# 缓存过期
CacheExpired: "Cache entry expired"

# 探索失败
ExplorationFailed: "Exploration failed"

# 验证失败
ValidationFailed: "Validation failed"
```

### 错误处理最佳实践

```python
try:
    result = coordinator.query_with_lessons(cell_id, query_type)
except CognitiveCellNotFound:
    # 处理认知细胞不存在
    coordinator.create_cognitive_cell(default_knowledge, default_pattern, default_behavior)
except CacheExpired:
    # 处理缓存过期
    result = coordinator.query_with_lessons(cell_id, query_type, use_cache=False)
except Exception as e:
    # 其他异常处理
    logger.error(f"Cognitive cell operation failed: {e}")
    raise
```

---

## 最佳实践

### 1. 认知细胞设计

```python
# 好的实践：语义化的知识表示
knowledge = {
    "type": "user",
    "id": "user_123",
    "attributes": {
        "name": "Alice",
        "preferences": ["tech", "music"],
        "behavior_history": ["search", "purchase"]
    }
}

# 避免：平铺的数据结构
knowledge = {
    "name": "Alice",
    "likes_music": True,
    "likes_tech": True
}
```

### 2. 缓存管理

```python
# 好的实践：设置合理的TTL
cache.store_lesson(lesson, ttl=3600)  # 1小时

# 避免：过长的TTL
cache.store_lesson(lesson, ttl=365*24*3600)  # 1年
```

### 3. 性能优化

```python
# 好的实践：批量操作
cells = [cell1, cell2, cell3]
results = coordinator.batch_query(cells)

# 避免：串行查询
results = []
for cell in cells:
    result = coordinator.query_with_lessons(cell.id)
    results.append(result)
```

---

## 版本历史

### v2.0.0 (2026-03-22)
- 新增 op1/op4/op7 集成功能
- 优化三重缓存系统
- 增强错误处理和监控

### v1.0.0 (2026-03-07)
- 初始版本发布
- 基础认知细胞功能
- 教训缓存支持

---

## 相关文档

- [认知细胞架构设计](../architecture/cognitive-cell-v2.md)
- [系统架构总览](../20-architecture/20-system-architecture.md)
- [性能优化指南](../performance/optimization.md)
- [监控和运维指南](../operations/cognitive-cell-ops.md)

---

**API文档版本**: 2.0.0
**最后更新**: 2026-03-22
**维护者**: @Prime
**文档状态**: 稳定