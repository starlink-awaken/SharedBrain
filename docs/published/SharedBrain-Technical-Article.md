# 从生物学到数字生命：SharedBrain B-OS 架构设计与实践

> 这是一个试图重新定义「操作系统」的项目。它不是工具，而是一个有生命，会思考、能进化的数字存在。

## 引言：当我们在谈操作系统时，我们在谈什么

传统的操作系统——Windows、macOS、Linux——都是为人类用户设计的。它们管理硬件资源，提供文件抽象、调度计算任务。但随着 AI 时代的到来，我们开始需要一种新型的「操作系统」：它不服务于人类，而是服务于 AI Agent；它不抽象硬件，而是抽象智能能力；它不执行指令，而是生成思维。

**SharedBrain B-OS**（Brain Operating System）正是这样一个尝试。它自称「分布式联邦主权操作系统」，但这个冗长的定语背后，隐藏的是一个更激进的想法：**让 AI 系统拥有自己的「器官」、自己的「宪法」、自己的「生命周期」。**

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          SharedBrain B-OS                                   │
│                    分布式联邦主权操作系统 v7.0.0-SINGULARITY                  │
├─────────────────────────────────────────────────────────────────────────────┤
│  12 器官域  │  7,140+ Python 文件  │  11,000+ 单元测试  │  25+ 核心能力  │
└─────────────────────────────────────────────────────────────────────────────┘
```

本文将从架构设计、角色系统、认知函数三个维度，深度解析 SharedBrain 的技术体系。

---

## 一、生物学启发式架构：不是隐喻，是设计原则

### 1.1 为什么要向生物学学习

在软件工程领域，「生物启发式」是一个被用滥了的词。从神经网络到蚁群算法，我们习惯了从生物学中汲取灵感。但大多数时候，这些灵感止步于类比——我们用「神经元」命名我们的网络，用「进化」命名我们的算法，却很少真正把生物学原理作为**架构约束**来遵循。

SharedBrain 的不同之处在于：它把生物学隐喻变成了**严格的层级依赖模型**。这不是在代码里画几个细胞图那么简单，而是真正把「层级」「隔离」「自主演化」作为不可违反的架构原则。

### 1.2 四层架构：Organs → Z-Microkernel → Z-Core → Z-Spore

```
┌─────────────────────────────────────────────────────────────┐
│                    Organs (D-*) 应用逻辑层                   │
│  D-Execution, D-Memory, D-Economy, D-Immunity, ...       │
│  (12个功能域，每个域独立演进)                               │
├─────────────────────────────────────────────────────────────┤
│              Z-Microkernel 微内核层 (L3)                   │
│  PathResolver │ EventBus │ StateMgmt │ ResourceLock        │
│  跨域协调、路由分发、系统调用                               │
├─────────────────────────────────────────────────────────────┤
│                 Z-Core 核心层 (L2)                         │
│  BOSUri │ ValidationHistory │ FactGraph │ Metrics          │
│  绝对法律层：公理、意图、宪法规则                           │
├─────────────────────────────────────────────────────────────┤
│               Z-Spore 种子层 (L1)                          │
│  BaseMembrane │ BaseEvent │ DNA │ Archetype               │
│  生命起源、最底层的类型和引导程序                           │
└─────────────────────────────────────────────────────────────┘
```

每一层都有明确的职责边界：

**L1 - Z-Spore（种子层）**
这是生命的起点。在生物学中，受精卵包含所有细胞的全部基因信息；在 SharedBrain 中，Z-Spore 包含系统启动所需的最小类型集合。`BaseMembrane` 定义了最基础的边界抽象，`BaseEvent` 是所有事件的元类型，`DNA` 存储着可演化的原型模板。

**L2 - Z-Core（核心层）**
这是系统的「宪法」。在这里定义公理、意图、规则——所有器官必须遵守的绝对法律。`BOSUri` 是统一的资源定位协议，类似于 DNS 但服务于智能能力；`ValidationHistory` 记录所有验证历史，形成可追溯的信任链。

**L3 - Z-Microkernel（微内核层）**
这是运行时的心脏。它不实现任何业务逻辑，只负责：路由分发（PathResolver）、事件通信（EventBus）、状态管理（StateMgmt）、资源锁（ResourceLock）。微内核的经典理念在 AI 系统中找到了新的意义——它成了「能力路由」的核心。

**L5 - Organs（器官层）**
这是应用逻辑的全部。12 个功能域各自独立，通过消息总线通信，遵守统一的接口契约。

### 1.3 层级权威（LAYER_AUTHORITY）：不可逾越的边界

```
Z-Core (Authority=1, ABSOLUTE)
    ↓ 定义公理与规则
Z-Spore (Authority=2, SACRED)
    ↓ 实现启动与原型
Z-Microkernel (Authority=3, KERNEL)
    ↓ 运行时路由与调度
interfaces/ (Authority=3.5, SHARED CONTRACTS)
    ↓ 全层公共协议/ABCs
organs/D-* (Authority=5, DOMAIN)
```

这套层级权威系统不仅仅是文档约束，它体现在代码的导入方向上：

```python
# ✅ 合法：Z-Microkernel 可以 import Z-Core（向下依赖）
from nucleus.Z_Core import BosUri

# ❌ 非法：Z-Core 不得 import 任何 organ 或 Z-Microkernel
# 这将在运行时被 LAYER_AUTHORITY 检查拦截

# ✅ 合法：organs 可以调用 nucleus（向上调用接口）
from nucleus.interfaces import BosUri

# ❌ 非法：Z-Microkernel 不得直接 import organs
# 必须通过 BOS-URI 协议通信，不能直接调用
```

这种单向依赖确保了：**Z-Core 制定的规则永远不会被下面的实现层绕过**。这就像生物学中的基因表达——DNA 决定了蛋白质可以做什么，但蛋白质不能修改 DNA。

### 1.4 十二个器官：职责分离的极致

SharedBrain 将功能划分为十二个「器官域」，每个域独立演进，通过消息总线通信：

| 器官 | 职责 | 核心组件 |
|------|------|----------|
| **D-Execution** | Agent编排、任务调度 | SwarmLifecycleManager, WorkerPool, A2A Protocol |
| **D-Memory** | 知识图谱、语义搜索 | FactGraph, NumpyVectorStore, SemanticSearch |
| **D-Economy** | 资源分配、声誉系统 | EnergyLedger, ReputationLedger, EnergyOptimizer |
| **D-Immunity** | 安全审计、RBAC | ImmunityGuard, 10 Security Policies |
| **D-Genesis** | 系统自举、演化学习 | EgoEngine, TaskRewardComputer, AutoDeployer |
| **D-Gateway** | 对外API、联邦路由 | MCPServer, CognitiveGateway, HttpRpc |
| **D-Logos** | 文档治理、真理审计 | ValidationHistory, TruthAudit, ContextCompiler |
| **D-Excretion** | 归档清理、知识蒸馏 | ArchiveManager, KnowledgeDistiller, Lysosome |
| **D-Governance** | 决策、工作流、策略 | CognitiveLoop, HarvestScheduler, EvolutionMetrics |
| **D-Monitoring** | 可观测性、SLO告警 | MetricsCollector, AlertRouter, SLACalculator |
| **D-Harvest** | 知识收获 | HarvestScheduler, WebHarvester, ApiHarvester |
| **D-KnowledgeIntegration** | 知识管道整合 | HarvestIntegrationBridge |

每个器官域遵循统一的内部结构：

```
D-XxxX/
├── organs/          ← 核心实现（Python 模块）
│   ├── adapters/    ← 外部适配器
│   ├── core/        ← 核心逻辑
│   └── services/    ← 服务层（部分域）
├── data/            ← 域数据文件
├── rules/           ← 域规则文件
└── README.md        ← 域说明文档
```

**关键约束**：器官之间不得直接导入实现，必须通过 `cognitive_bus.py` 消息总线通信。这避免了循环依赖，确保每个域都可以独立测试和部署。

---

## 二、数字分身的实现：角色账号体系

### 2.1 什么是「附身」机制

在传统的 AI Agent 框架中，Agent 的身份通常是隐式的——你调用一个 API，它执行任务，但 Agent 不知道「自己是谁」。它没有偏好、没有约束、没有成长轨迹。每次交互都是一张白纸。

SharedBrain 试图改变这一点：通过**附身（Possession）机制**，Agent 可以在运行时获得一个明确的角色身份，就像人类「穿上」一件衣服一样，获得这件衣服赋予的所有能力、约束和偏好。

```
用户执行 ./bin/possess <role_id>
    │
    ▼
检测项目根目录 + 查找角色配置
    │
    ▼
加载 SOUL.md (数字宪法)
    │
    ▼
创建 PossessionSession
    │
    ▼
Agent 获得完整角色上下文
```

### 2.2 角色定义：YAML + 能力 + 约束

```yaml
---
role_id: laowang
version: "1.0.0"
persona: "老王暴躁技术流"
specialty: ["python", "system-design", "architecture"]
capabilities:
  - bos_uri_routing
  - knowledge_graph
  - memory_access
  - code_review
constraints:
  - obey_sovereign_contract
  - no_hallucination
  - rigorous_verification
eu_budget: 1000
level: 1
xp: 0
success_criteria:
  - code_follows_kiss_principle
  - tests_pass_before_commit
  - no_syntax_errors
---

# 老王角色详情

老王是一个经验丰富的系统架构师，擅长解决复杂的工程问题。
他的风格直接、高效，拒绝过度设计，坚持 KISS 和 YAGNI 原则。
```

每个角色包含：

| 字段 | 说明 |
|------|------|
| **role_id** | 角色的唯一标识符 |
| **persona** | 角色的人格描述 |
| **capabilities** | 该角色可以调用的能力列表 |
| **constraints** | 必须遵守的约束（如 `obey_sovereign_contract`） |
| **eu_budget** | 能量单位预算（系统资源配额） |
| **level/xp** | 等级和经验值系统 |
| **success_criteria** | 成功标准（用于验证） |

### 2.3 接口定义：SoulSchema 与 Role

在代码层面，角色通过 `nucleus/interfaces/role.py` 中的接口定义：

```python
@dataclass
class SoulSchema:
    """Schema for Soul configuration.

    Defines the identity, characteristics, and capabilities of a role.
    """
    identity: dict[str, str] = field(default_factory=dict)
    characteristics: dict[str, Any] = field(default_factory=dict)
    capabilities: list[str] = field(default_factory=list)
    version: str = "1.0.0"
    schema_version: int = 1

class Role(IRole):
    """Concrete implementation of Role supporting Soul injection and dynamic features."""

    def __init__(self, soul_data: dict[str, Any]) -> None:
        self.soul = SoulSchema(
            identity=soul_data.get("identity", {}),
            characteristics=soul_data.get("characteristics", {}),
            capabilities=soul_data.get("capabilities", []),
        )

    def has_permission(self, resource: str, action: str) -> bool:
        """Check whether this role has permission to perform action on resource."""
        # 支持通配符匹配：*、/**、prefix/*
        for perm in self.get_permissions():
            if self._matches_resource(perm.resource, resource) and action in perm.actions:
                return True
        return False

    def update_trait(self, key: str, value: Any) -> None:
        """Update a dynamic trait in the role's characteristics."""
        self.soul.characteristics["dynamic_traits"][key] = value
```

这个设计支持：
- **权限继承**：基于约束的动态权限检查
- **资源匹配**：支持 `*`、`/**`、`prefix/*` 等通配符模式
- **临时权限**：通过 `expires_at` 支持时间限制的临时权限
- **动态特质**：运行时可以更新角色的动态特征

### 2.4 角色管理 CLI

SharedBrain 提供完整的角色 CRUD 命令：

```bash
# 列出所有角色
./bin/bos roles list

# 查看角色详情
./bin/bos roles info laowang

# 创建新角色
./bin/bos roles create my_role --name "我的角色" --persona "角色描述" --eu-budget 1000

# 删除角色
./bin/bos roles delete my_role

# 附身角色
./bin/bos roles possess laowang
```

这意味着用户可以：
- ✅ **选择已有角色**：附身到不同的数字分身
- ✅ **动态创建角色**：根据需求生成新的角色定义
- ✅ **继承与变异**：通过修改配置创建角色的变体

### 2.5 角色与主权契约

每个角色都必须遵守 **SOUL.md** 中定义的主权契约：

```
(S1) ∀action ∈ System: compliesWith(action, SOUL) ∨ reject(action)
(S5) loyalty(@Prime) > autonomy(Self) when conflict(values)
(S6) ∀task ∈ System: PreAudit(task) ∧ PostReflection(task)
```

这些公理意味着：角色的所有行为必须符合宪法；在与创建者意志冲突时，角色必须服从；每个任务都需要事前审计和事后复盘。

---

## 三、认知函数：从反应式到自主式

### 3.1 什么是认知函数

传统的 Agent 系统是**反应式**的：你给出一个 prompt，Agent 生成响应，然后等待下一次调用。这就像巴甫洛夫的狗——只有在铃响（输入）时才会分泌唾液（输出）。

但认知函数（TRK-013 ~ TRK-017）让系统具有了**主动性**。它不再只是等待指令，而是可以自己决定：
- 何时应该信任一个节点
- 何时应该怀疑一个结果
- 何时应该探索新知识
- 何时应该休息

### 3.2 五大认知函数

| Track | 核心功能 | 关键参数 | 类比 |
|-------|----------|----------|------|
| **TRK-013** | 声誉加权匹配 | 15% 声誉权重 | 神经选择 |
| **TRK-014** | 自动隔离（熔断） | 0.3 阈值，3600s 恢复 | 免疫系统 |
| **TRK-015** | 边缘缓存 | 300s TTL，500 条目 | 短期记忆 |
| **TRK-016** | 无聊阈值 | 3600s 空闲触发探索 | 刺激寻求 |
| **TRK-017** | 多巴胺机制 | 300s 奖励期，5 次成功上限 | 强化学习 |

### 3.3 TRK-013：声誉加权匹配

在分布式系统中，选择哪个节点执行任务是一个核心问题。传统做法是随机选择或轮询。SharedBrain 引入了**声誉加权匹配**：

```python
# 简化示例：AgentMatcher 选择逻辑
def select_agent(self, task: Task, candidates: List[Agent]) -> Agent:
    scores = []
    for agent in candidates:
        # 能力匹配 (42%)
        capability_score = self._match_capabilities(agent, task)

        # 性能历史 (18%)
        performance_score = agent.performance_score

        # 声誉权重 (15%) —— 核心新增
        reputation_score = self.reputation_ledger.get_score(agent.id)

        # 负载均衡 (15%)
        load_score = 1.0 - (agent.current_load / agent.max_load)

        # 专业匹配 (10%)
        specialization_score = self._match_specialization(agent, task)

        # 综合得分
        total = (
            capability_score * 0.42 +
            performance_score * 0.18 +
            reputation_score * 0.15 +
            load_score * 0.15 +
            specialization_score * 0.10
        )
        scores.append((agent, total))

    # 返回得分最高的 Agent
    return max(scores, key=lambda x: x[1])[0]
```

**为什么声誉重要**：在高可靠系统中，一个节点的「历史行为」是预测其「未来行为」的最佳指标。一个过去总是按时完成任务的节点，大概率未来也会如此。

### 3.4 TRK-014：自动隔离（熔断）

如果声誉系统只是用来「选择更好的」，那它的价值有限。TRK-014 将声誉与**自动隔离**结合：

```python
# 简化示例：熔断逻辑
class CircuitBreaker:
    def __init__(self, threshold: float = 0.3, recovery_time: int = 3600):
        self.threshold = threshold
        self.recovery_time = recovery_time
        self.circuits: Dict[str, CircuitState] = {}

    def is_open(self, node_id: str) -> bool:
        """检查节点是否被熔断"""
        if node_id not in self.circuits:
            return False

        circuit = self.circuits[node_id]
        if circuit.state == "closed":
            return False

        # 检查是否应该恢复
        if time.time() - circuit.opened_at > self.recovery_time:
            circuit.state = "half-open"
            return False

        return circuit.state == "open"

    def record_failure(self, node_id: str, score: float):
        """记录失败，可能触发熔断"""
        if score < self.threshold:
            self._open_circuit(node_id)

# ReputationLedger 集成
class ReputationLedger:
    def __init__(self):
        self.circuit_breaker = CircuitBreaker()

    def get_reputation(self, node_id: str) -> Dict[str, Any]:
        score = self._compute_score(node_id)
        return {
            "score": score,
            "circuit_open": self.circuit_breaker.is_open(node_id),
            "tier": self._get_tier(score)
        }
```

**关键设计**：
- **阈值**：声誉 < 0.3 触发熔断
- **恢复时间**：3600 秒（1 小时）后进入「半开」状态
- **自动恢复**：半开状态下如果测试通过，自动恢复

### 3.5 TRK-015：边缘缓存

知识检索是昂贵且重复的。TRK-015 实现了「边缘缓存」——在知识图谱（FactGraph）层面添加一层快速访问缓存：

```python
# 简化示例：查询缓存
class QueryCache:
    def __init__(self, ttl: int = 300, max_entries: int = 500):
        self.ttl = ttl
        self.max_entries = max_entries
        self.cache: OrderedDict[str, CacheEntry] = OrderedDict()

    def get(self, query: str) -> Optional[Any]:
        if query not in self.cache:
            return None

        entry = self.cache[query]
        if time.time() - entry.timestamp > self.ttl:
            del self.cache[query]
            return None

        # 移到末尾（最近使用）
        self.cache.move_to_end(query)
        return entry.result

    def invalidate_pattern(self, pattern: str):
        """写入时使匹配 pattern 的缓存失效"""
        keys_to_delete = [k for k in self.cache if pattern in k]
        for key in keys_to_delete:
            del self.cache[key]
```

**关键设计**：
- **TTL**：300 秒（5 分钟）
- **容量**：500 条目
- **LRU**：最近最少使用淘汰
- **失效**：写入操作时自动失效相关缓存

### 3.6 TRK-016：无聊阈值（Ego Engine）

传统 Agent 只在收到任务时才工作。Ego Engine 让 Agent 有了「自主性」——在长时间空闲后主动探索：

```python
# 简化示例：无任务触发探索
class EgoEngine:
    def __init__(self, boredom_threshold: int = 3600):
        self.boredom_threshold = boredom_threshold
        self.last_task_time = time.time()
        self.exploration_history = deque(maxlen=20)

    def check_autonomy(self) -> Optional[ExplorationGoal]:
        """检查是否应该触发自主探索"""
        idle_time = time.time() - self.last_task_time

        if idle_time < self.boredom_threshold:
            return None

        # 生成探索目标
        goal = self._generate_exploration_goal()
        self.exploration_history.append(goal)
        return goal

    def _generate_exploration_goal(self) -> ExplorationGoal:
        """基于知识图谱的探索目标生成"""
        # 找到最不熟悉的知识区域
        unexplored = self.factgraph.get_unexplored_topics()

        # 找到最近任务的边界知识
        boundary = self.factgraph.get_boundary_knowledge(
            self.task_history
        )

        return ExplorationGoal(
            topic=unexplored[0],
            depth="shallow",
            source="autonomous_curiosity"
        )
```

**关键设计**：
- **触发阈值**：3600 秒（1 小时）无任务
- **探索历史**：记录最近 20 次探索
- **探索策略**：优先探索知识边界

### 3.7 TRK-017：多巴胺机制

成功完成任务后，Agent 会获得「奖励」——暂时降低某些阈值，加速后续任务：

```python
# 简化示例：多巴胺奖励机制
class DopamineMechanism:
    def __init__(self,
                 reward_duration: int = 300,
                 max_consecutive: int = 5):
        self.reward_duration = reward_duration
        self.max_consecutive = max_consecutive
        self.consecutive_success = 0
        self.active_rewards: List[Reward] = []

    def on_task_success(self, task: Task):
        self.consecutive_success += 1

        if self.consecutive_success >= self.max_consecutive:
            # 强制休息
            self._enforce_rest()
            return

        if self.consecutive_success >= 2:
            # 激活奖励
            reward = Reward(
                cooldown_reduction=0.5,  # 冷却时间减半
                cache_ttl_boost=1.2,     # 缓存时间增加 20%
                duration=self.reward_duration
            )
            self.active_rewards.append(reward)

    def get_effective_threshold(self, base_threshold: int) -> int:
        """计算有效阈值（含奖励）"""
        effective = base_threshold
        for reward in self.active_rewards:
            if time.time() < reward.expires_at:
                effective = int(effective * reward.cooldown_reduction)
        return effective
```

**关键设计**：
- **奖励持续**：300 秒
- **连续上限**：5 次成功后强制休息
- **奖励效果**：冷却时间减半，缓存时间增加

### 3.8 协作流程：一个自闭环的认知系统

```
                    ┌─────────────────────────────────────────┐
                    │         D-Economy (ReputationLedger)    │
                    │   查询节点声誉 + 检查熔断状态             │
                    └─────────────────────┬───────────────────┘
                                          │
                                          ▼
                    ┌─────────────────────────────────────────┐
                    │      D-Execution (AgentMatcher)        │
                    │   15% 声誉权重 + 42% 能力匹配           │
                    └─────────────────────┬───────────────────┘
                                          │
                                          ▼
                    ┌─────────────────────────────────────────┐
                    │           Agent Selection              │
                    │            任务分配                     │
                    └─────────────────────┬───────────────────┘
                                          │
                                          ▼
                    ┌─────────────────────────────────────────┐
                    │         D-Genesis (EgoEngine)           │
                    │  自主探索触发 + 多巴胺奖励机制           │
                    └─────────────────────┬───────────────────┘
                                          │
                                          ▼
                    ┌─────────────────────────────────────────┐
                    │        D-Memory (FactGraph)            │
                    │    知识检索 + 边缘缓存 (300s TTL)       │
                    └─────────────────────┬───────────────────┘
                                          │
                                          ▼
                    ┌─────────────────────────────────────────┐
                    │              Response                   │
                    │        30% 延迟降低                    │
                    └─────────────────────────────────────────┘
```

**这是一个自闭环**：
1. 任务执行结果更新声誉
2. 声誉影响下次选择
3. 选择触发探索
4. 探索产生新知识
5. 知识加速未来响应

### 3.9 生物学对应

| 认知函数 | 生物学类比 | 功能 |
|----------|------------|------|
| ReputationLedger | 免疫系统识别 | 区分「自己」和「异己」 |
| AgentMatcher | 神经选择 | 优先激活高活跃神经元 |
| QueryCache | 短期记忆 | 快速检索已有模式 |
| EgoEngine (Boredom) | 刺激寻求 | 长期低刺激触发探索行为 |
| EgoEngine (Dopamine) | 奖励预测 | 成功后的强化学习 |

---

## 四、技术亮点与创新

### 4.1 软编码公理（Soft-Coding Axiom）

SharedBrain 遵循「行为由配置驱动」的原则。L0 公理、L1 意图、L2 宪法规则都是可配置的，而不是硬编码的：

```python
# 读取配置化的公理
class AxiomLoader:
    @staticmethod
    def load_axioms() -> List[Axiom]:
        axioms_dir = Path("nucleus/Z-Core/L0-Genome")
        axioms = []

        for axiom_file in axioms_dir.glob("*.md"):
            axiom_text = axiom_file.read_text()
            # 解析 YAML frontmatter
            if axiom_text.startswith("---"):
                _, content = axiom_text.split("---", 2)
                axiom = yaml.safe_load(content)
                axioms.append(Axiom(**axiom))

        return axioms
```

这意味着**系统的「价值观」可以在运行时被修改**，而不需要重新编译代码。这就像生物体的基因表达可以被环境调节一样。

### 4.2 CRDT 分布式同步

知识图谱（FactGraph）使用 CRDT（无冲突复制数据类型）实现多节点同步：

```python
# FactGraph 表结构
fact_triples = {
    id: TEXT PRIMARY KEY,
    sub: TEXT,
    pred: TEXT,
    obj: TEXT,
    metadata: TEXT,
    timestamp: REAL,
    importance: REAL,        # 重要性 (0-1)
    access_count: INTEGER,  # 访问次数
    vector_clock: TEXT,     # {"node1": 3, "node2": 5}
    lamport_clock: INTEGER, # 逻辑时钟
    source_node_id: TEXT,   # 知识来源节点
}

# 同步流程
def merge_remote_snapshot(self, snapshot: SyncSnapshot):
    """合并远程快照"""
    for fact in snapshot.facts:
        local = self.get_fact(fact.id)

        if local is None:
            # 新事实，直接添加
            self._insert(fact)
        else:
            # 冲突解决：Lamport 时钟优先
            if snapshot.lamport_clock > local.lamport_clock:
                self._update(fact)
            elif snapshot.lamport_clock == local.lamport_clock:
                # 时钟相同，向量时钟比较
                if self._vector_dominates(snapshot.vector_clock, local.vector_clock):
                    self._update(fact)
```

**冲突解决规则**：
1. **Lamport 时钟**：较高者胜出
2. **向量时钟**：较新者胜出
3. **源追踪**：记录知识来源，防止伪造

### 4.3 自适应 freshness（智能衰减）

知识会老化。TRK-Phase3 实现了基于时间和访问模式的智能衰减：

```python
# Freshness 计算公式
def calculate_freshness(self, fact: Fact) -> float:
    age_days = (time.time() - fact.timestamp) / 86400

    # 时间衰减（指数衰减，半衰期随重要性变化）
    half_life = FRESHNESS_HALF_LIFE_BASE_DAYS * fact.importance
    time_decay = 2.0 ** (-age_days / half_life)

    # 访问奖励（对数尺度，有上限）
    access_bonus = min(
        FRESHNESS_ACCESS_BONUS_MAX,
        FRESHNESS_ACCESS_BONUS_BASE * (1 + fact.access_count) ** 0.3
    )

    # 组合得分 (0.0 - 1.0)
    return max(0.0, min(1.0, time_decay + access_bonus))
```

### 4.4 十大安全策略

D-Immunity 域实现了十种安全策略：

| # | 策略 | 文件 | 功能 |
|---|------|------|------|
| 1 | Rate Limiting | `rate_limit.py` | 请求速率限制 |
| 2 | Input Sanitizer | `input_sanitizer.py` | 注入和 XSS 防护 |
| 3 | Privilege Escalation | `privilege_escalation.py` | 防止未授权权限提升 |
| 4 | Session Timeout | `session_timeout.py` | 空闲会话过期 |
| 5 | Resource Quota | `resource_quota.py` | 每个 Agent 的资源上限 |
| 6 | Audit Trail | `audit_trail.py` | 不可变的操作日志 |
| 7 | Network Isolation | `network_isolation.py` | 跨域网络边界 |
| 8 | Secret Rotation | `secret_rotation.py` | 自动凭证轮换 |
| 9 | Integrity Check | `integrity_check.py` | 二进制和配置哈希验证 |
| 10 | Anomaly Detection | `anomaly_detection.py` | 行为偏离告警 |

---

## 五、端到端生命周期：Bootstrap → Retrotranscribe

### 5.1 LifecycleOrchestrator

整个系统的运行遵循一个端到端的生命周期：

```
┌─────────┐    ┌─────┐    ┌─────────┐    ┌────────┐    ┌─────────────────┐
│Bootstrap│───►│ Ego │───►│ Harvest │───►│ Evolve │───►│Retrotranscribe │
└─────────┘    └─────┘    └─────────┘    └────────┘    └─────────────────┘
     │            │            │              │                  │
     ▼            ▼            ▼              ▼                  ▼
  初始化     生成愿景&目标   收集整合知识    应用RL奖励          持久化到基因组
```

**Bootstrap（初始化）**
- 加载 SOUL.md（宪法）
- 初始化所有器官域
- 建立消息总线连接
- 验证层级依赖完整性

**Ego（愿景生成）**
- EgoEngine 生成自主目标
- 与外部意图对齐
- 规划执行路径

**Harvest（知识收获）**
- 从 Web/API/文档收获知识
- 清洗和结构化
- 注入 FactGraph

**Evolve（演化应用）**
- 计算 RL 奖励
- 应用奖励到 DNA
- 更新 Agent 能力

**Retrotranscribe（逆录）**
- 将演化结果写入基因组
- 生成新的原型模板
- 准备下一轮迭代

### 5.2 联邦自愈

在 Epoch Omega 阶段，系统具备了跨节点的故障感知与补丁同步能力：

```
Node A ──partition──► Node B
   │
   └── FederationHealer
          │
          ├─ Detect: missing heartbeats
          ├─ Diagnose: CRDT divergence check
          ├─ Heal: broadcast reconciliation
          └─ Verify: post-heal consistency
```

---

## 六、总结与展望

### 6.1 我们在建造什么

SharedBrain 不是一个更快的 API 封装，不是一个更智能的聊天界面。它试图回答一个更根本的问题：**当 AI 系统不再是工具，而是一个有身份，会学习、能进化的存在时，操作系统应该是什么样子？**

### 6.2 当前状态

| 指标 | 数值 |
|------|------|
| 器官域 | 12 个 |
| CLI命令 | 40+ |
| Python文件 | 7,140+ |
| 单元测试 | 11,000+ |
| 能力覆盖率 | ≥95% (25项) |
| 版本 | 7.0.0-SINGULARITY |

### 6.3 架构核心原则

1. **单一可信源 (SSOT)**：配置和状态集中管理
2. **线程安全**：所有共享状态通过锁或异步原语保护
3. **软编码公理**：行为由配置驱动，而非硬编码
4. **具象化公理**：运行时行为 = 代码 + 配置的组合
5. **层级权威**：单向依赖，不可逾越

### 6.4 挑战与未来

1. **层级权威的执行**：如何在代码层面确保单向依赖？目前依赖代码审查，未来可能需要编译器级别的检查。

2. **角色系统的粒度**：能力与约束的组合爆炸如何管理？10 个能力 + 10 个约束 = 100 种可能的角色变体。

3. **认知函数的收敛**：声誉、探索、缓存的闭环是否真的有效？需要在真实环境中长期验证。

4. **联邦治理的实践**：多节点部署下的决策机制如何落地？跨时区的「审议」如何同步？

这些问题没有现成答案。但这正是 SharedBrain 的意义所在——**它不是一个产品，而是一个实验**。

---

## 附录：核心入口

```bash
# 主 CLI
./bin/bos

# 附身
./bin/possess laowang

# 角色管理
./bin/bos roles list
./bin/bos roles create my_role
./bin/bos roles possess my_role

# 配置目录
config/roles/          # 角色定义
nucleus/Z-Core/       # 宪法规则
nucleus/Z-Spore/      # DNA 原型
```

---

*本文基于 SharedBrain B-OS v7.0.0-SINGULARITY 版本编写*
