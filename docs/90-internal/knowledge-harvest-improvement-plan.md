# 知识收割功能改进方案

> **目标**: 将知识收割功能成熟度从 3.2/5 提升至 4.5/5
> **时间线**: 分三个阶段，共 8 周

---

## 📋 问题清单

### 🔴 P0 - 紧急问题

| # | 问题 | 影响 | 预计工作量 |
|---|------|------|-----------|
| 1 | FactGraph 核心测试薄弱 (仅 2 个测试) | 高 | 2 天 |
| 2 | ReflectionEngine 完全无测试 | 高 | 1 天 |
| 3 | 跨域集成测试缺失 | 高 | 3 天 |
| 4 | KnowledgeDistiller Mock 过重 | 中 | 1 天 |

### 🟡 P1 - 重要问题

| # | 问题 | 影响 | 预计工作量 |
|---|------|------|-----------|
| 5 | 性能基准测试空白 | 中 | 2 天 |
| 6 | 错误恢复测试缺失 | 中 | 2 天 |
| 7 | CRDT 合并测试不足 | 中 | 1 天 |

---

## 🎯 Phase 1: 测试基础强化 (Week 1-2)

### Task 1.1: FactGraph 核心测试扩展

**文件**: `tests/unit/organs/D-Memory/test_fact_graph.py`

**目标**: 从 2 个测试扩展到 25+ 个测试

```python
# 新增测试用例

class TestFactGraphConcurrency:
    """并发写入冲突测试"""
    def test_concurrent_triple_add():
        """多线程同时添加三元组"""

    def test_write_lock_acquisition():
        """写锁获取测试"""

    def test_transaction_rollback():
        """事务回滚测试"""

class TestFactGraphQueryDepth:
    """递归查询深度测试"""
    def test_recursive_query_depth_limit():
        """递归深度限制"""

    def test_path_query_performance():
        """路径查询性能"""

class TestFactGraphLargeScale:
    """大规模测试"""
    def test_100k_facts_query_performance():
        """10 万 Facts 查询性能基准"""

    def test_batch_insert_efficiency():
        """批量插入效率"""

class TestFactGraphCRDT:
    """CRDT 合并测试"""
    def test_conflict_resolution():
        """冲突解决"""

    def test_last_write_wins():
        """最后写入优先"""

    def test_merge_preserves_all_facts():
        """合并保留所有事实"""
```

**验收标准**:
- [ ] 25+ 测试用例通过
- [ ] 覆盖率 > 85%
- [ ] 并发测试通过
- [ ] 性能基准建立

---

### Task 1.2: ReflectionEngine 测试创建

**新文件**: `tests/unit/organs/D-Immunity/test_reflection_engine.py`

```python
"""测试文件结构"""

class TestReflectionTrigger:
    """反思触发条件"""
    def test_trigger_on_task_failure():
        """任务失败时触发"""

    def test_trigger_on_anomaly_detected():
        """检测到异常时触发"""

    def test_trigger_cooldown():
        """触发冷却期"""

class TestReflectionAnalysis:
    """反思分析"""
    def test_behavioral_fingerprint_analysis():
        """行为指纹分析"""

    def test_pattern_recognition():
        """模式识别"""

    def test_root_cause_extraction():
        """根因提取"""

class TestReflectionIntegration:
    """集成测试"""
    def test_reflection_to_retrospective():
        """反思 → 复盘"""

    def test_reflection_to_learning():
        """反思 → 学习"""
```

**验收标准**:
- [ ] 20+ 测试用例通过
- [ ] 触发逻辑完整
- [ ] 分析功能验证

---

### Task 1.3: 跨域集成测试

**新文件**: `tests/integration/test_knowledge_harvest_e2e.py`

```python
"""端到端知识收割流程测试"""

def test_full_harvest_pipeline():
    """
    完整流程:
    1. 模拟任务完成
    2. 触发 Retrospective.record()
    3. 运行 HarvestScheduler.RunDueTasks()
    4. 执行 KnowledgeDistiller.distill_intelligence()
    5. 验证 FactGraph 写入
    6. 触发 LearningOrchestrator
    """

def test_harvest_to_graph_loop():
    """收割 → 图谱循环"""

def test_graph_to_learn_loop():
    """图谱 → 学习循环"""

def test_learn_to_apply_loop():
    """学习 → 应用循环"""
```

**验收标准**:
- [ ] 完整流程测试通过
- [ ] 数据流转验证
- [ ] 闭环完整性确认

---

## 🎯 Phase 2: 质量与性能提升 (Week 3-4)

### Task 2.1: 减少 Mock 依赖

**KnowledgeDistiller 真实调用测试**

```python
# tests/unit/organs/D-Memory/test_knowledge_distiller_real.py

class TestKnowledgeDistillerReal:
    """使用真实 Gateway 的测试"""

    @pytest.fixture
    def real_gateway(self):
        """真实 Gateway 实例"""
        from cognitive_gateway import Gateway
        return Gateway()

    def test_distill_with_real_llm(self, real_gateway):
        """真实 LLM 调用测试"""

    def test_distill_error_handling(self, real_gateway):
        """错误处理测试"""
```

---

### Task 2.2: 性能基准测试套件

**新文件**: `tests/performance/test_knowledge_harvest_performance.py`

```python
"""性能基准测试"""

def test_harvest_1000_adrs_throughput():
    """收割 1000 个 ADR 的吞吐量"""

def test_factgraph_query_latency_p99():
    """FactGraph 查询延迟 P99"""

def test_concurrent_harvest_workers():
    """并发收割 Workers 性能"""

def test_memory_usage_under_load():
    """负载下内存使用"""

def test_knowledge_distillation_latency():
    """知识蒸馏延迟"""
```

**性能目标**:
- 1000 ADR 收割 < 30 秒
- FactGraph 查询 P99 < 100ms
- 并发 10 Workers 无退化

---

### Task 2.3: 错误恢复测试

**新文件**: `tests/chaos/test_knowledge_harvest_resilience.py`

```python
"""错误恢复测试"""

def test_database_corruption_recovery():
    """数据库损坏恢复"""

def test_network_partition_handling():
    """网络分区处理"""

def test_partial_failure_recovery():
    """部分失败恢复"""

def test_idempotent_harvest():
    """幂等收割验证"""
```

---

## 🎯 Phase 3: 高级特性 (Week 5-8)

### Task 3.1: 智能衰减算法

```python
# organs/D_Governance/organs/harvest_scheduler.py

class AdaptiveFreshness:
    """自适应新鲜度计算"""

    def compute(self, created_at: str, access_history: list) -> float:
        """
        基于访问频率的动态衰减

        - 最近访问 = 衰减慢
        - 长期未访问 = 衰减快
        """
        base_score = 1.0

        # 访问频率加成
        access_boost = min(0.3, len(access_history) * 0.05)

        # 时间衰减
        days_old = self._days_since(created_at)
        time_decay = 0.95 ** days_old

        return min(1.0, base_score * time_decay + access_boost)
```

---

### Task 3.2: 分布式知识同步

```python
# organs/D-Memory/organs/knowledge_sync.py

class CRDTKnowledgeSync:
    """CRDT 知识同步"""

    def sync_fact_graph(self, remote_facts: list):
        """同步远程 Facts"""

    def resolve_conflicts(self, local_fact, remote_fact):
        """冲突解决"""

    def broadcast_updates(self, updates: list):
        """广播更新"""
```

---

## 📊 成功指标

### Phase 1 完成标准
- [ ] FactGraph 测试覆盖 > 85%
- [ ] ReflectionEngine 测试覆盖 > 80%
- [ ] 跨域集成测试通过

### Phase 2 完成标准
- [ ] 性能基准达标
- [ ] Mock 依赖减少 50%
- [ ] 错误恢复测试通过

### Phase 3 完成标准
- [ ] 智能衰减算法上线
- [ ] 分布式同步可用
- [ ] 整体成熟度达到 4.5/5

---

## 🗓️ 时间表

| 周次 | 任务 | 交付物 |
|------|------|--------|
| W1 | FactGraph 测试扩展 | 25+ 测试用例 |
| W1 | ReflectionEngine 测试 | 20+ 测试用例 |
| W2 | 跨域集成测试 | E2E 测试套件 |
| W3 | 减少 Mock 依赖 | 真实调用测试 |
| W3 | 性能基准测试 | 性能报告 |
| W4 | 错误恢复测试 | 韧性测试套件 |
| W5-6 | 智能衰减算法 | 自适应新鲜度 |
| W7-8 | 分布式知识同步 | CRDT 同步 |

---

## 🚀 立即行动 (今天)

### Action 1: 创建 ReflectionEngine 测试文件
```bash
touch /Volumes/Model/Workspace/SharedBrain/tests/unit/organs/D-Immunity/test_reflection_engine.py
```

### Action 2: 扩展 FactGraph 测试
```bash
# 编辑 tests/unit/organs/D-Memory/test_fact_graph.py
# 添加并发、CRDT、性能测试
```

### Action 3: 创建 E2E 集成测试
```bash
touch /Volumes/Model/Workspace/SharedBrain/tests/integration/test_knowledge_harvest_e2e.py
```

---

需要我开始执行这些改进吗？
