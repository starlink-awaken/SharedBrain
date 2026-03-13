---
Type: Design Document
Status: DRAFT
Version: 1.0.0
Owner: '@Builder'
Updated: '2026-03-14'
Date: 2026-03-05
Authority: docs/AGENTS.md
---

# NKS ML 增强设计方案

## 执行摘要

基于历史数据训练 ML 模型，提升 NKS 的智能化水平：
- 风险预测准确率目标: 70% → 90%
- 测试选择覆盖率目标: 80% → 95%
- 变更推荐接受率目标: 60% → 85%
## 2. 数据基础设施

### 2.1 数据收集管道

```
┌─────────────────────────────────────────────────────────────┐
│                    ML Data Pipeline                         │
├─────────────────────────────────────────────────────────────┤
│  Sources:                                                   │
│  ├── Git History (commits, diffs, messages)                │
│  ├── CI/CD Results (test results, build status)            │
│  ├── Issue Tracker (bug reports, feature requests)         │
│  ├── Code Review (comments, approvals)                     │
│  └── Runtime Logs (errors, exceptions)                     │
├─────────────────────────────────────────────────────────────┤
│  Feature Store (SQLite/Parquet):                           │
│  ├── code_features.db      - 代码静态特征                  │
│  ├── change_features.db    - 变更历史特征                  │
│  ├── test_history.db       - 测试结果历史                  │
│  └── fault_records.db      - 故障记录                      │
├─────────────────────────────────────────────────────────────┤
│  Training Data Generation:                                  │
│  ├── Positive samples: 变更 + 后续故障                     │
│  ├── Negative samples: 变更 + 无故障                       │
│  └── Feature vectors: 提取 + 归一化                        │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 特征存储设计

```python
# organs/D-Memory/organs/nks/ml/feature_store.py

@dataclass
class ChangeFeatures:
    """变更特征向量"""
    change_id: str
    
    # 代码特征
    lines_added: int
    lines_deleted: int
    files_changed: int
    cyclomatic_complexity: float
    nesting_depth: int
    
    # 依赖特征
    affected_entities: int
    affected_tests: int
    critical_path_length: int
    
    # 历史特征
    file_fault_history_6m: int
    author_fault_rate: float
    
    # 时间特征
    day_of_week: int
    days_since_release: int
    
    # 目标标签 (用于训练)
    had_fault: bool  # 是否引入故障
    fault_severity: int  # 故障严重程度

@dataclass
class TestSelectionFeatures:
    """测试选择特征"""
    change_id: str
    test_file: str
    
    # 共现特征
    co_occurrence_count: int  # 同时变更次数
    historical_failure_rate: float
    
    # 相似性特征
    code_similarity: float  # 代码语义相似度
    call_graph_distance: int  # 调用图距离
    
    # 时间特征
    last_failure_days_ago: int
    last_execution_result: bool
    
    # 目标标签
    will_fail: bool
```

### 2.3 数据收集实现

```python
class MLDataCollector(BaseMembrane):
    """收集 ML 训练数据"""
    
    def collect_from_git_history(
        self,
        since: datetime,
        until: datetime
    ) -> list[ChangeFeatures]:
        """从 Git 历史收集变更数据"""
        # 1. 获取所有 commits
        # 2. 提取代码变更
        # 3. 计算静态特征
        # 4. 关联后续故障 (通过 issue tracker)
        pass
    
    def collect_test_results(
        self,
        test_run_id: str
    ) -> list[TestSelectionFeatures]:
        """收集测试结果数据"""
        # 记录哪些测试通过了，哪些失败了
        pass
    
    def build_training_dataset(
        self,
        window: timedelta = timedelta(days=180)
    ) -> tuple[np.ndarray, np.ndarray]:
        """构建训练数据集"""
        # X: 特征矩阵
        # y: 目标向量
        pass
```
## 4. 系统集成

### 4.1 与现有 NKS 集成

```python
# 集成到 ImpactAnalyzer
class MLEnhancedImpactAnalyzer(ImpactAnalyzer):
    def __init__(self, *args, ml_predictor: MLRiskPredictor = None, **kwargs):
        super().__init__(*args, **kwargs)
        self.ml_predictor = ml_predictor or MLRiskPredictor()
    
    def analyze_impact(self, changed_files, change_description, author):
        # 1. 基础影响分析
        base_report = super().analyze_impact(changed_files)
        
        # 2. ML 风险预测
        ml_prediction = self.ml_predictor.predict(
            changed_files, change_description, author
        )
        
        # 3. 融合评分
        combined_risk = 0.4 * base_report.risk_score + 0.6 * ml_prediction.risk_probability
        
        # 4. 添加 ML 解释
        return MLImpactReport(
            **base_report.__dict__,
            ml_risk_score=ml_prediction.risk_probability,
            combined_risk_score=combined_risk,
            risk_factors=ml_prediction.top_contributing_features,
            confidence=ml_prediction.confidence
        )

# 集成到 SmartTestSelector
class MLEnhancedTestSelector(SmartTestSelector):
    def __init__(self, *args, ranker: TestRanker = None, **kwargs):
        super().__init__(*args, **kwargs)
        self.ranker = ranker or TestRanker()
    
    def select_tests(self, changed_files, **kwargs):
        # 1. 候选测试 (传统方法)
        candidates = self._get_candidate_tests(changed_files)
        
        # 2. ML 排序
        ranked = self.ranker.rank(
            changed_files,
            candidates,
            top_k=kwargs.get('max_tests', 50)
        )
        
        return TestSelectionReport(
            selected_tests=ranked,
            selection_breakdown={"ml_ranked": len(ranked)}
        )
```

### 4.2 反馈循环

```
实际执行结果 → 数据收集 → 模型再训练 → 部署更新
     ↑                                              ↓
     └────────────── 持续改进 ←──────────────────────┘

频率:
- 在线学习: 每次测试执行后立即更新
- 增量训练: 每天一次 (夜间)
- 全量训练: 每周一次 (周末)
```
## 6. 评估指标

### 6.1 技术指标

| 指标 | 当前 | 目标 | 测量方式 |
|------|------|------|----------|
| 风险预测准确率 | 70% | 90% | Precision@Recall=0.8 |
| 测试选择覆盖率 | 80% | 95% | 故障检测率 |
| 测试执行节省 | - | 60% | 减少的测试数/总测试数 |
| 推荐准确率 | 60% | 85% | Top-5 命中率 |
| 模型延迟 | - | <50ms | P99 预测时间 |

### 6.2 业务指标

| 指标 | 目标 |
|------|------|
| 故障逃逸率 | 降低 50% |
| 平均修复时间 | 降低 30% |
| CI 时间 | 降低 40% |
| 开发者满意度 | +20 NPS |
## 8. 资源需求

### 8.1 计算资源

| 任务 | CPU | 内存 | 存储 | 频率 |
|------|-----|------|------|------|
| 数据收集 | 2 cores | 4GB | 10GB | 每日 |
| 模型训练 | 8 cores | 16GB | 50GB | 每周 |
| 在线预测 | 1 core | 2GB | - | 实时 |

### 8.2 存储需求

- 特征存储: ~1GB (6 个月历史)
- 模型文件: ~100MB
- 训练数据: ~5GB
**设计完成**: 2026-03-05
**状态**: 待评审
**推荐**: 启动实施
