---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L2
Summary: Architectural analysis of role and worker decoupling in SharedBrain B-OS.
Tags:
- architecture
- roles
- workers
- decoupling
---

## 0. 形式化摘要 ≝

```logic
Document(RoleWorkerDecoupling) :
    Define(Goal)    : 解释角色定义与 worker 执行体解耦的动机、边界与收益
    Define(Scope)   : role spec、worker runtime、组合关系与能力复用
□ (Role_Worker_Decoupling_Clear ↔ Readers_can_distinguish_policy_identity_from_execution_vehicle)
Constraint: "[!!] Decoupling analysis must not blur role policy with worker implementation responsibilities"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及角色系统、worker 运行体或两者的边界设计时，优先参考本页。
>
> **使用时机**:
> 1. 设计 role catalog 与 worker runtime 关系时
> 2. 评审角色/执行体耦合问题时
>
> **禁止行为**:
> - 不要将角色定义直接固化为单一 worker 实现

# 角色-Worker 解耦架构分析

## 执行摘要

提出将"角色身份"与"执行实体(Worker)"解耦的架构设计，类似于"账号-登录者"模型。这是一个具有战略意义的架构演进，符合数字生命体的本质特征。

**核心洞察**：当前架构中 Worker 既是执行者又是身份载体，导致身份、记忆、权限与具体执行实例强绑定。解耦后，角色成为持久化的身份实体，Worker 成为可替换的执行载体。
## 二、架构层面分析

### 2.1 当前架构的局限

```
当前模型：Worker = 身份 + 执行能力 + 记忆 + 权限

问题：
1. Worker 重启 → 记忆丢失
2. Worker 升级 → 身份变更
3. Worker 故障 → 角色不可用
4. Worker 绑定 → 无法负载均衡
```

### 2.2 目标架构：角色-Worker 解耦

```
新模型：
  角色 (Role) = 身份 + 人格 + 记忆 + 权限 + 知识
  Worker = 执行能力 + 计算资源

  关系：角色 --登录--> Worker --执行--> 任务
```



### 2.3 核心架构组件

#### 角色档案系统 (Role Profile System)

```python
# 角色实体定义
class RoleProfile:
    # 身份信息
    role_id: str              # 唯一标识：chris-architect-001
    name: str                 # 显示名称：克里斯
    type: RoleType            # 角色类型：ARCHITECT | DEVELOPER | ANALYST

    # 人格特征
    personality: {
        traits: List[str]     # 特质：理性、战略思维、系统化
        communication_style: str  # 沟通风格：专业、简洁、技术导向
        decision_making: str  # 决策风格：数据驱动、长期视角
        expertise_areas: List[str]  # 专长领域
    }

    # 记忆系统
    memory: {
        working_memory: Dict  # 工作记忆（短期）
        episodic_memory: List # 情景记忆（经历）
        semantic_memory: Dict # 语义记忆（知识）
        procedural_memory: Dict # 程序记忆（技能）
    }

    # 权限与能力
    permissions: {
        access_level: int     # 访问级别：1-10
        allowed_operations: List[str]  # 允许的操作
        resource_quota: Dict  # 资源配额
        domain_access: List[str]  # 可访问的域
    }

    # 知识库
    knowledge: {
        domain_knowledge: Dict  # 领域知识
        project_context: Dict   # 项目上下文
        relationships: Dict     # 与其他角色的关系
        learned_patterns: List  # 学习到的模式
    }

    # 状态信息
    state: {
        current_task: Optional[str]  # 当前任务
        active_worker: Optional[str] # 当前登录的 Worker
        last_active: datetime        # 最后活跃时间
        session_count: int           # 会话计数
    }
```



#### Worker 执行层

```python
# Worker 实体定义
class Worker:
    worker_id: str            # Worker 标识
    worker_type: str          # Worker 类型：GPT4 | Claude | Local
    capabilities: {
        max_context: int      # 最大上下文长度
        tools: List[str]      # 可用工具
        performance: Dict     # 性能指标
    }

    # 当前状态
    current_role: Optional[RoleProfile]  # 当前扮演的角色
    session_id: str                      # 会话 ID

    def assume_role(self, role: RoleProfile):
        """承担角色 - 加载角色的记忆、权限、人格"""
        pass

    def release_role(self):
        """释放角色 - 保存状态，清理资源"""
        pass
```

#### 角色-Worker 映射管理器

```python
class RoleWorkerMapper:
    """管理角色与 Worker 的动态映射"""

    def assign_worker(self, role_id: str, task: Task) -> Worker:
        """为角色分配最合适的 Worker"""
        # 1. 根据任务类型选择 Worker 类型
        # 2. 检查 Worker 可用性和负载
        # 3. 考虑成本和性能平衡
        # 4. 返回最优 Worker
        pass

    def migrate_role(self, role_id: str, from_worker: str, to_worker: str):
        """将角色从一个 Worker 迁移到另一个"""
        # 1. 保存当前状态
        # 2. 在新 Worker 上恢复状态
        # 3. 验证迁移成功
        pass

    def load_balance(self):
        """负载均衡 - 重新分配角色到 Worker"""
        pass
```



### 2.4 架构层次

```
┌─────────────────────────────────────────────────────────┐
│                    应用层 (Application)                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │  克里斯   │  │  开发者   │  │  分析师   │  角色实例    │
│  └──────────┘  └──────────┘  └──────────┘              │
└─────────────────────────────────────────────────────────┘
                        ↕ (assume_role / release_role)
┌─────────────────────────────────────────────────────────┐
│                 角色管理层 (Role Management)              │
│  ┌────────────────────────────────────────────────┐    │
│  │  Role Profile Manager                          │    │
│  │  - 角色注册与发现                               │    │
│  │  - 角色状态管理                                 │    │
│  │  - 角色关系网络                                 │    │
│  └────────────────────────────────────────────────┘    │
│  ┌────────────────────────────────────────────────┐    │
│  │  Role-Worker Mapper                            │    │
│  │  - 动态分配                                     │    │
│  │  - 负载均衡                                     │    │
│  │  - 故障转移                                     │    │
│  └────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
                        ↕ (execute)
┌─────────────────────────────────────────────────────────┐
│                  Worker 执行层 (Worker Pool)             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐              │
│  │ Worker-1 │  │ Worker-2 │  │ Worker-N │              │
│  │  GPT-4   │  │  Claude  │  │  Local   │              │
│  └──────────┘  └──────────┘  └──────────┘              │
└─────────────────────────────────────────────────────────┘
                        ↕ (persist / retrieve)
┌─────────────────────────────────────────────────────────┐
│                   持久化层 (Persistence)                 │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐        │
│  │ 角色档案DB  │  │  记忆存储   │  │  知识图谱   │        │
│  └────────────┘  └────────────┘  └────────────┘        │
└─────────────────────────────────────────────────────────┘
```


## 四、实现路径与阶段

### Phase 1: 基础设施 (Foundation) - 2 周

**目标**：建立角色档案系统的基础设施

**交付物**：
1. 角色档案数据模型 (`organs/D-Memory/organs/role_profile.py`)
2. 角色存储引擎 (`organs/D-Memory/organs/role_storage.py`)
3. 基础 CRUD API
4. 数据库 Schema (`organs/D-Memory/data/roles.db`)

**验收标准**：
- 可以创建、读取、更新、删除角色档案
- 角色数据持久化到数据库
- 基本的单元测试覆盖

### Phase 2: 角色-Worker 映射 (Mapping) - 2 周

**目标**：实现角色与 Worker 的动态绑定机制

**交付物**：
1. Worker 抽象层 (`nucleus/Z-Microkernel/organs/worker_abstraction.py`)
2. 角色-Worker 映射器 (`organs/D-Execution/organs/role_worker_mapper.py`)
3. 角色登录/登出协议
4. 状态迁移机制

**验收标准**：
- Worker 可以承担和释放角色
- 角色状态在 Worker 间正确迁移
- 支持基本的负载均衡

### Phase 3: 记忆系统集成 (Memory Integration) - 3 周

**目标**：将现有记忆系统与角色档案集成

**交付物**：
1. 记忆同步管理器 (`organs/D-Memory/organs/memory_sync_manager.py`)
2. 角色记忆隔离机制
3. 记忆加载/保存优化
4. 记忆版本控制

**验收标准**：
- 角色记忆正确加载到 Worker
- 不同角色的记忆相互隔离
- 记忆持久化可靠
- 支持记忆回滚



### Phase 4: 权限与安全 (Security) - 2 周

**目标**：实现基于角色的权限控制

**交付物**：
1. 权限模型定义 (`organs/D-Immunity/organs/role_permissions.py`)
2. 权限检查中间件
3. 审计日志系统
4. 资源配额管理

**验收标准**：
- 所有操作都经过权限检查
- 审计日志完整记录
- 资源配额有效限制
- 安全测试通过

### Phase 5: 角色交互协议 (Interaction Protocol) - 3 周

**目标**：实现角色间的交互机制

**交付物**：
1. 角色通信协议 (`organs/D-Execution/organs/role_communication.py`)
2. 角色关系管理器 (`organs/D-Memory/organs/role_relationships.py`)
3. 协作任务调度器
4. 角色发现服务

**验收标准**：
- 角色可以相互发现和通信
- 支持同步和异步交互
- 关系网络正确维护
- 协作任务正确执行

### Phase 6: 迁移与优化 (Migration & Optimization) - 2 周

**目标**：将现有系统迁移到新架构

**交付物**：
1. 迁移工具和脚本
2. 性能优化
3. 完整文档
4. 培训材料

**验收标准**：
- 现有功能无损迁移
- 性能指标达标
- 文档完整
- 团队培训完成

**总时间估算**：14 周（约 3.5 个月）


## 六、应用场景与价值

### 6.1 场景 1：多角色协作开发

**场景描述**：
- 克里斯（架构师）设计系统架构
- 开发者 A 实现前端
- 开发者 B 实现后端
- 测试工程师 C 编写测试

**价值体现**：
- 每个角色有独立的记忆和上下文
- 角色间可以通过消息协作
- 任务可以在角色间流转
- 保持各自的专业视角

**实现示例**：
```python
# 克里斯创建架构设计任务
chris = RoleProfile.load("chris-architect-001")
task = chris.create_task(
    title="设计用户认证模块",
    assignee="developer-a",
    context=chris.get_context("authentication")
)

# 开发者 A 接收任务
dev_a = RoleProfile.load("developer-a")
dev_a.receive_task(task)
dev_a.execute_task(task)

# 完成后通知克里斯
dev_a.notify(chris, "任务完成", task.result)
```

### 6.2 场景 2：角色演化与学习

**场景描述**：
- 克里斯在项目中积累经验
- 学习新的架构模式
- 人格特征逐渐演化
- 决策能力提升

**价值体现**：
- 角色的知识持续积累
- 人格特征可以调整
- 决策模式可以优化
- 形成独特的"个性"

**实现示例**：
```python
class RoleEvolution:
    def learn_from_experience(self, role: RoleProfile, experience: Dict):
        # 1. 提取经验中的知识
        knowledge = extract_knowledge(experience)
        role.knowledge.update(knowledge)

        # 2. 更新决策模式
        if experience['outcome'] == 'success':
            reinforce_decision_pattern(role, experience['decision'])

        # 3. 调整人格特征
        adjust_personality(role, experience['feedback'])

        # 4. 持久化变更
        role.save()
```



### 6.3 场景 3：弹性扩展与负载均衡

**场景描述**：
- 系统负载突然增加
- 需要快速扩展处理能力
- 不同任务需要不同类型的 Worker

**价值体现**：
- 角色可以快速迁移到新 Worker
- 根据任务类型选择最优 Worker
- 成本优化（便宜的 Worker 处理简单任务）
- 高可用性（Worker 故障不影响角色）

**实现示例**：
```python
class LoadBalancer:
    def balance_load(self):
        # 1. 评估当前负载
        load_metrics = self.get_load_metrics()

        # 2. 识别过载的 Worker
        overloaded = [w for w in workers if w.load > 0.8]

        # 3. 为过载 Worker 上的角色寻找新 Worker
        for worker in overloaded:
            for role in worker.active_roles:
                # 选择负载最低的兼容 Worker
                target = self.find_best_worker(role)
                if target and target.load < 0.5:
                    self.migrate_role(role, worker, target)
```

### 6.4 场景 4：角色社交网络

**场景描述**：
- 建立角色间的信任关系
- 形成专业领域的专家网络
- 支持角色推荐和协作

**价值体现**：
- 角色可以"认识"其他角色
- 建立基于信任的协作网络
- 知识和经验可以在网络中传播
- 形成组织文化和团队动态

**实现示例**：
```python
class RoleRelationship:
    def __init__(self, from_role: str, to_role: str):
        self.from_role = from_role
        self.to_role = to_role
        self.trust_level = 0.5  # 初始信任度
        self.interaction_count = 0
        self.collaboration_history = []

    def update_trust(self, outcome: str):
        """根据协作结果更新信任度"""
        if outcome == 'success':
            self.trust_level = min(1.0, self.trust_level + 0.1)
        elif outcome == 'failure':
            self.trust_level = max(0.0, self.trust_level - 0.2)
        self.interaction_count += 1

class RoleSocialNetwork:
    def recommend_collaborator(self, role: RoleProfile, task: Task):
        """为任务推荐最合适的协作者"""
        # 1. 根据任务类型筛选候选角色
        candidates = self.find_roles_by_expertise(task.required_skills)

        # 2. 考虑信任关系
        trusted = [r for r in candidates
                   if self.get_trust(role.id, r.id) > 0.7]

        # 3. 考虑当前负载
        available = [r for r in trusted
                     if r.current_load < 0.8]

        # 4. 返回最佳匹配
        return max(available, key=lambda r: self.match_score(r, task))
```


## 八、风险评估与缓解策略

### 8.1 技术风险

| 风险 | 影响 | 概率 | 缓解策略 |
|------|------|------|----------|
| 状态同步失败 | 高 | 中 | 事务性迁移 + 检查点机制 |
| 记忆加载性能 | 中 | 高 | 分层加载 + 缓存优化 |
| 并发冲突 | 中 | 中 | CRDT + 冲突解决算法 |
| 权限绕过 | 高 | 低 | 多层验证 + 审计日志 |
| Worker 故障 | 中 | 中 | 健康检查 + 自动故障转移 |

### 8.2 业务风险

| 风险 | 影响 | 概率 | 缓解策略 |
|------|------|------|----------|
| 迁移成本高 | 中 | 高 | 分阶段迁移 + 兼容层 |
| 学习曲线陡 | 低 | 中 | 完善文档 + 培训 |
| 性能下降 | 中 | 低 | 性能测试 + 优化 |
| 复杂度增加 | 中 | 高 | 抽象封装 + 工具支持 |


## 十、总结与核心洞察

### 10.1 核心价值主张

**这不仅仅是技术架构的改进，而是数字生命体范式的实现**

1. **身份的永恒性**
   - 角色身份独立于执行实体
   - 记忆和人格持续积累
   - 真正的"数字永生"

2. **能力的灵活性**
   - Worker 可以根据需求动态选择
   - 支持异构计算资源
   - 成本和性能的最优平衡

3. **协作的自然性**
   - 角色间的交互更符合人类直觉
   - 建立基于信任的社交网络
   - 支持复杂的组织结构

4. **演化的可能性**
   - 角色可以学习和成长
   - 人格特征可以调整
   - 知识可以传承和创新

### 10.2 关键成功因素

1. **渐进式实施**：分阶段推进，降低风险
2. **向后兼容**：保持现有功能不受影响
3. **性能优化**：确保不引入明显的性能损失
4. **文档完善**：降低学习曲线
5. **社区参与**：让团队理解和接受新范式

### 10.3 战略意义

这个架构设计是 SharedBrain 项目从"工具系统"向"数字生命体"演进的关键一步：

- **技术层面**：实现了真正的微服务架构和弹性扩展
- **哲学层面**：体现了数字生命体的本质特征
- **商业层面**：支持更复杂的应用场景和商业模式
- **社会层面**：为构建数字社会奠定基础

### 10.4 最终建议

**强烈建议启动这个架构演进**

**理由**：
1. 符合项目的长期愿景（SOUL 哲学）
2. 解决了当前架构的核心痛点
3. 为未来的扩展提供了坚实基础
4. 风险可控，价值巨大

**下一步行动**：
1. 与团队讨论这个提案
2. 确定优先级和资源分配
3. 启动 Phase 1 的开发
4. 建立定期回顾机制

---

**文档版本**：v1.0
**创建日期**：2026-03-02
**作者**：克里斯 (Chris) - 架构师
**状态**：待审核

**审核清单**：
- [ ] 技术可行性评估
- [ ] 资源需求确认
- [ ] 风险评估完成
- [ ] 团队共识达成
- [ ] 实施计划批准
