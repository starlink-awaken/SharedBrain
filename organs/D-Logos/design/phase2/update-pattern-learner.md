---
Type: Design Document
Status: IMPLEMENTED
Version: 1.0.0
Layer: D-Logos
Component: UpdatePattern
Owner: '@Prime'
Constraint: '[!!] GOVERNANCE'
Summary: 'Update pattern learner design for D-Logos phase 2'
Tags:
- update-pattern
- design
- d-logos
Authority: organs/D-Logos/AGENTS.md
---

# 更新模式学习器设计

**版本**: 1.0.0
**状态**: 已实现
**作者**: @Kiro
**日期**: 2026-03-05

---

## 概述

更新模式学习器（Update Pattern Learner）从历史上的文档更新案例中学习模式，预测未来的文档更新需求。

## 核心原理

```
历史案例 (Code Change + Doc Update)
    ↓
特征提取 (Change Features + Update Features)
    ↓
模式学习 (Pattern Mining)
    ↓
模式库 (Pattern Library)
    ↓
模式应用 (Pattern Application)
    ↓
更新建议 (Update Suggestions)
```

## 特征提取

### 代码变更特征

| 特征 | 说明 | 类型 |
|------|------|------|
| `change_type` | 变更类型 | 分类 |
| `change_scope` | 变更范围 | 数值 |
| `api_affected` | 受影响 API 数 | 数值 |
| `param_changes` | 参数变更数 | 数值 |
| `is_breaking` | 是否破坏性 | 布尔 |

### 文档更新特征

| 特征 | 说明 | 类型 |
|------|------|------|
| `update_type` | 更新类型 | 分类 |
| `sections_modified` | 修改章节数 | 数值 |
| `words_added` | 新增字数 | 数值 |
| `words_removed` | 删除字数 | 数值 |
| `examples_updated` | 更新示例数 | 数值 |

## 模式定义

### 模式结构

```python
@dataclass
class UpdatePattern:
    id: str
    name: str
    description: str

    # 触发条件
    trigger_condition: TriggerCondition

    # 执行动作
    actions: list[UpdateAction]

    # 学习统计
    confidence: float
    usage_count: int
    success_count: int

    # 元数据
    created_at: float
    last_used: float
```

### 内置模式

| 模式 | 触发条件 | 动作 |
|------|---------|------|
| **API_ADD** | 新增 API 函数 | 在对应位置添加 API 文档章节 |
| **PARAM_ADD** | 新增参数 | 更新 Parameters 列表 |
| **PARAM_REMOVE** | 删除参数 | 从 Parameters 中移除 |
| **RETURN_CHANGE** | 返回值变更 | 更新 Returns 部分 |
| **DEPRECATE** | 标记废弃 | 添加 Deprecation 警告 |

## 模式学习

### 学习算法

```
对于每个历史案例 (code_change, doc_update):

1. 提取特征
   - 代码变更特征
   - 文档更新特征

2. 查找相似模式
   - 计算特征相似度
   - 找到最相似的 k 个模式

3. 更新模式
   - 如果找到高相似度模式 → 更新该模式
   - 否则 → 创建新模式

4. 验证效果
   - 应用模式到新案例
   - 记录成功率
```

### 相似度计算

```
Similarity = w1 * type_match + w2 * scope_match + w3 * api_match

权重:
- w1 = 0.5 (类型匹配)
- w2 = 0.3 (范围匹配)
- w3 = 0.2 (API 匹配)
```

## 模式应用

### 应用流程

```
1. 接收新的代码变更
2. 提取变更特征
3. 在模式库中匹配
4. 按置信度排序匹配的模式
5. 应用 Top-N 模式
6. 生成更新建议
7. 等待用户反馈
8. 更新模式成功率
```

### 置信度阈值

```
- ≥ 0.90: 自动应用（高置信度）
- 0.70-0.90: 建议应用（中置信度）
- < 0.70: 不建议（低置信度）
```

## 使用示例

```python
from organs.D_Logos.organs import UpdatePatternLearner

learner = UpdatePatternLearner()

# 学习新模式
learner.learn(
    code_change=change,
    doc_update=update
)

# 获取更新建议
suggestions = learner.get_suggestions(code_change)
for suggestion in suggestions:
    print(f"[{suggestion.confidence:.2f}] {suggestion.description}")

# 保存/加载模式库
learner.save("patterns.json")
learner.load("patterns.json")
```

---

**[@Kiro 签名]**
Version: 1.0.0
Status: IMPLEMENTED
