---
Type: Design Document
Status: DRAFT
Version: 1.0.0
Owner: '@Builder'
Date: 2026-03-05
Authority: docs/AGENTS.md
---

# NKS ML 增强设计方案

## 执行摘要

基于历史数据训练 ML 模型，提升 NKS 的智能化水平：
- 风险预测准确率目标: 70% → 90%
- 测试选择覆盖率目标: 80% → 95%
- 变更推荐接受率目标: 60% → 85%

---

## 1. ML 应用场景

### 1.1 智能风险预测

**问题**: 当前风险评分基于启发式规则，准确率有限

**ML 方案**:
```
输入: 变更特征 (代码复杂度、变更范围、历史故障率)
输出: 风险概率 (0-1) + 风险类型分类

特征工程:
- 代码特征: 变更行数、循环复杂度、嵌套深度
- 历史特征: 该文件过去 6 个月故障次数、修复时间
- 依赖特征: 影响的上游/下游节点数量、关键路径长度
- 作者特征: 该作者的代码质量历史
- 时间特征: 星期几、是否临近发布

模型: Gradient Boosting (XGBoost/LightGBM)
目标: 预测变更是否会导致故障 (二分类)
```

**集成点**:
```python
# 当前
risk_score = heuristic_score(change_type, impact_count)

# ML 增强
risk_prediction = ml_predictor.predict(change_features)
final_score = 0.4 * heuristic_score + 0.6 * ml_prediction
```

### 1.2 自适应测试选择

**问题**: 静态规则无法适应项目演进

**ML 方案**:
```
输入: 变更文件 + 历史测试结果
输出: 测试优先级排序

特征工程:
- 文件-测试共现: 该文件变更时各测试的失败历史
- 代码相似性: 变更代码与测试覆盖代码的相似度
- 时间衰减: 最近失败的测试权重更高
- 故障传播: 基于调用图的影响传播概率

模型: Learning to Rank (LambdaMART)
目标: 排序测试，使高失败概率的测试优先执行
```

**在线学习**:
```python
# 每次测试执行后更新模型
if test_result.changed:
    model.partial_fit(change_features, test_result.passed)
```

### 1.3 智能变更推荐

**问题**: Agent 不知道应该修改哪些文件

**ML 方案**:
```
输入: 需求描述 (自然语言) 或 故障报告
输出: 推荐修改的文件列表 + 置信度

特征工程:
- 语义匹配: 需求描述与代码文档的语义相似度
- 历史模式: 类似需求过去修改了哪些文件
- 故障关联: 故障关键词与代码实体的关联度
- 架构约束: 基于依赖图的可达性分析

模型: 
- 文本编码: Sentence-BERT
- 文件排序: Neural Ranker (BERT-based)
目标: Top-5 推荐包含实际修改文件
```

---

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

---

## 3. 模型架构

### 3.1 模型选择

| 任务 | 模型 | 理由 |
|------|------|------|
| 风险预测 | XGBoost | 表格数据，特征重要性好解释 |
| 测试排序 | LambdaMART | Learning to Rank，NDCG 优化 |
| 文件推荐 | CodeBERT + MLP | 代码语义理解，端到端训练 |
| 异常检测 | Isolation Forest | 检测异常变更模式 |

### 3.2 模型训练管道

```python
# organs/D-Memory/organs/nks/ml/training.py

class ModelTrainer:
    """模型训练管理"""
    
    def __init__(self, feature_store: FeatureStore):
        self.feature_store = feature_store
        self.models: dict[str, Any] = {}
    
    def train_risk_predictor(
        self,
        training_data: pd.DataFrame
    ) -> XGBClassifier:
        """训练风险预测模型"""
        model = XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1
        )
        
        X = training_data[feature_columns]
        y = training_data['had_fault']
        
        # 时间序列分割 (避免数据泄露)
        split_idx = int(len(X) * 0.8)
        X_train, X_val = X.iloc[:split_idx], X.iloc[split_idx:]
        y_train, y_val = y.iloc[:split_idx], y.iloc[split_idx:]
        
        model.fit(
            X_train, y_train,
            eval_set=[(X_val, y_val)],
            early_stopping_rounds=10
        )
        
        # 评估
        y_pred = model.predict(X_val)
        precision = precision_score(y_val, y_pred)
        recall = recall_score(y_val, y_pred)
        
        self.logger.info(f"Risk model - Precision: {precision:.2f}, Recall: {recall:.2f}")
        
        return model
    
    def train_test_ranker(
        self,
        training_data: pd.DataFrame
    ) -> LGBMRanker:
        """训练测试排序模型"""
        model = LGBMRanker(
            objective="lambdarank",
            metric="ndcg",
            ndcg_at=[5, 10]
        )
        
        # Group by change_id for ranking
        groups = training_data.groupby('change_id').size().values
        
        model.fit(
            training_data[feature_columns],
            training_data['will_fail'],
            group=groups
        )
        
        return model
```

### 3.3 模型服务

```python
# organs/D-Memory/organs/nks/ml/predictor.py

class MLRiskPredictor(BaseMembrane):
    """ML 风险预测服务"""
    
    def __init__(
        self,
        model_path: Optional[str] = None,
        feature_extractor: FeatureExtractor = None
    ):
        self.model = self._load_model(model_path)
        self.feature_extractor = feature_extractor or FeatureExtractor()
    
    def predict(
        self,
        changed_files: list[str],
        change_description: str,
        author: str
    ) -> RiskPrediction:
        """预测变更风险"""
        # 1. 提取特征
        features = self.feature_extractor.extract(
            changed_files, change_description, author
        )
        
        # 2. 模型预测
        risk_prob = self.model.predict_proba([features])[0][1]
        
        # 3. 特征重要性解释
        shap_values = self._explain_prediction(features)
        
        return RiskPrediction(
            risk_probability=risk_prob,
            risk_level=self._probability_to_level(risk_prob),
            top_contributing_features=shap_values,
            confidence=self._estimate_confidence(features)
        )
    
    def _explain_prediction(self, features: np.ndarray) -> list[tuple[str, float]]:
        """使用 SHAP 解释预测结果"""
        explainer = shap.TreeExplainer(self.model)
        shap_values = explainer.shap_values(features)
        
        # 返回 top-5 影响特征
        feature_names = self.feature_extractor.feature_names
        return sorted(
            zip(feature_names, shap_values),
            key=lambda x: abs(x[1]),
            reverse=True
        )[:5]
```

---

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

---

## 5. 实施路线图

### Phase 1: 数据基础建设 (2 周)

**Week 1: 数据收集**
- 实现 Git 历史解析器
- 构建 Feature Store
- 关联 issue tracker 数据

**Week 2: 特征工程**
- 实现代码特征提取
- 实现历史特征计算
- 数据验证和清洗

**产出**: 可运行的数据管道，训练数据集

### Phase 2: 模型开发 (2 周)

**Week 3: 风险预测模型**
- 训练 XGBoost 模型
- 超参数调优
- A/B 测试验证

**Week 4: 测试排序模型**
- 训练 LambdaMART 模型
- 评估 NDCG 指标
- 在线学习实现

**产出**: 3 个训练好的模型，预测 API

### Phase 3: 集成部署 (2 周)

**Week 5: 系统集成**
- 集成到 ImpactAnalyzer
- 集成到 TestSelector
- 实现反馈循环

**Week 6: 监控与优化**
- 模型性能监控
- 预测准确率仪表盘
- 漂移检测

**产出**: 生产就绪的 ML 增强 NKS

---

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

---

## 7. 风险评估

| 风险 | 概率 | 影响 | 缓解措施 |
|------|------|------|----------|
| 数据不足 | 中 | 高 | 冷启动策略 + 规则兜底 |
| 模型漂移 | 高 | 中 | 自动再训练 + 监控 |
| 预测延迟 | 低 | 中 | 模型量化 + 缓存 |
| 解释性差 | 中 | 低 | SHAP 解释 + 特征重要性 |

---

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

---

## 9. 总结

### 核心创新点

1. **多模态特征**: 代码 + 历史 + 时间 + 作者
2. **在线学习**: 实时适应项目演进
3. **可解释 AI**: SHAP 解释每个预测
4. **渐进部署**: 规则 + ML 混合，风险可控

### 预期收益

- 故障预测准确率: +20%
- CI 时间节省: -40%
- 开发者效率: +30%

### 下一步行动

1. ✅ 批准设计方案
2. 启动 Phase 1: 数据基础建设
3. 搭建 MLflow 实验跟踪
4. 收集基线指标

---

**设计完成**: 2026-03-05
**状态**: 待评审
**推荐**: 启动实施
