---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# 大模型 Token 太贵？用上下文压缩，成本直降 90%

来源: https://mp.weixin.qq.com/s/RdWFq0648evYt16JWgaOTg
标签: #token #compression #llmlingua #cost #optimization
收集日期: 2026-03-25

## 核心观点

> 上下文压缩能节省 70-90% token 成本，LLMLingua 是中文场景首选方案。

## 三大核心痛点

**痛点 1：长对话场景**
- 50 轮对话：15,000 tokens
- 超出上下文限制

**痛点 2：多文档检索**
- RAG 检索出 10 个文档，每个 2000 tokens
- 总计 20,000 tokens，直接超限

**痛点 3：长文档处理**
- 10 万字报告，上下文只有 256K
- 全丢进去？token 不够
- 删减？怕漏掉关键信息

## 主流压缩方案对比

| 方案 | 原理 | 压缩率 | 速度 | 中文支持 |
|------|------|--------|------|----------|
| **LLMLingua** | 语言模型困惑度 | 5-10 倍 | 快 | ⭐⭐⭐⭐⭐ |
| **Selective Context** | 信息熵选择 | 3-5 倍 | 中 | ⭐⭐⭐⭐ |
| **LongLLM** | 专门优化 | 5-8 倍 | 快 | ⭐⭐⭐ |
| **规则压缩** | 去重 + 删停用词 | 2-3 倍 | 快 | ⭐⭐⭐ |

## LLMLingua 实战（首选方案）

### 核心思想

用语言模型的困惑度判断信息重要性，保留关键信息，删除冗余内容。

### 安装与配置

```bash
pip install lmcompressor
python -c "from lmcompressor import PromptCompressor; print('✅ 安装成功')"
```

### 基础用法

```python
from lmcompressor import PromptCompressor

# 初始化压缩器
compressor = PromptCompressor(
    model_name='microsoft/llmlingua-2-xlm-roberta-large-meetingbank'
)

# 压缩上下文
compressed = compressor.compress_prompt(
    context=context,
    question="年假怎么折算？",
    ratio=0.3  # 压缩到 30%
)
```

**效果**：压缩前 15000 字 → 压缩后 4500 字，压缩比 3.3 倍

### 关键参数

| 参数 | 说明 | 推荐值 |
|------|------|--------|
| `ratio` | 压缩比例（0-1） | 0.2-0.5 |
| `target_token` | 目标 token 数 | 根据模型定 |
| `compress_type` | 压缩类型 | "context" |

### 调参建议

```python
# 场景 1：长对话（保留关键信息）
ratio=0.3  # 保留 30%

# 场景 2：多文档检索（激进压缩）
ratio=0.1  # 保留 10%

# 场景 3：长文档摘要（平衡压缩）
ratio=0.2  # 保留 20%
```

## Selective Context 实战

### 核心思想

计算每个句子/段落的信息熵，保留高信息量内容，删除低信息量内容。

### 安装与使用

```bash
pip install selective-context
```

```python
from selective_context import SelectiveContext

sc = SelectiveContext(
    model_type='llama2',
    model_path='path/to/llama2'
)

compressed, _ = sc.compress(
    long_text,
    compress_ratio=0.5
)
```

### 与 LLMLingua 对比

| 维度 | LLMLingua | Selective Context |
|------|-----------|-------------------|
| 压缩率 | 5-10 倍 | 3-5 倍 |
| 速度 | 快 | 中 |
| 中文支持 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| 易用性 | 简单 | 较复杂 |
| 推荐度 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |

## 规则压缩：轻量方案

### 核心思想

不依赖大模型，用规则删除冗余内容：
- 删除停用词（的、了、是...）
- 删除重复内容
- 删除无关标点
- 缩写常用词

### 代码实现

```python
import re

class RuleCompressor:
    """规则压缩器"""

    def __init__(self):
        self.stopwords = set([
            '的', '了', '是', '在', '就', '都', '而', '及', '与',
            '着', '和', '或', '一个', '没有', '我们', '你们'
        ])

    def compress(self, text, ratio=0.5):
        # 1. 删除多余空格
        text = re.sub(r'\s+', ' ', text)

        # 2. 删除停用词
        words = text.split()
        compressed_words = [w for w in words if w not in self.stopwords]
        compressed = ' '.join(compressed_words)

        # 3. 删除重复句子
        sentences = compressed.split('。')
        unique_sentences = list(dict.fromkeys(sentences))
        compressed = '。'.join(unique_sentences)

        # 4. 截断到目标长度
        target_len = int(len(text) * ratio)
        compressed = compressed[:target_len]

        return compressed
```

### 优缺点

**优点**：
- ✅ 无需额外模型
- ✅ 速度极快
- ✅ 可解释性强

**缺点**：
- ❌ 压缩率低（2-3 倍）
- ❌ 可能影响语义
- ❌ 需要维护停用词表

## 混合压缩：取长补短

### 核心思想

结合多种方案，取长补短：
- 规则压缩：快速去冗余
- LLM 压缩：智能压缩
- 保护关键信息：实体、数字

### 代码实现

```python
class HybridCompressor:
    """混合压缩器"""

    def __init__(self):
        from lmcompressor import PromptCompressor
        self.llm_compressor = PromptCompressor(
            model_name='microsoft/llmlingua-2-xlm-roberta-large-meetingbank'
        )
        self.rule_compressor = RuleCompressor()

    def compress(self, context, question, ratio=0.3):
        # 1. 规则压缩（快速去冗余）
        rule_compressed = self.rule_compressor.compress(
            context, ratio=0.7
        )

        # 2. 提取关键信息（实体、数字）
        key_entities = self.extract_entities(context)

        # 3. LLM 压缩
        llm_compressed = self.llm_compressor.compress_prompt(
            context=rule_compressed,
            question=question,
            ratio=ratio
        )

        # 4. 保护关键信息
        final_compressed = self.protect_entities(
            llm_compressed, key_entities
        )

        return final_compressed
```

## 效果实测

### 压缩率测试

| 场景 | 规则压缩 | LLMLingua | 混合压缩 |
|------|----------|-----------|----------|
| 长对话 | 2.5 倍 | 8.3 倍 | 7.5 倍 |
| 多文档 | 2.8 倍 | 9.1 倍 | 8.2 倍 |
| 长文档 | 3.0 倍 | 7.8 倍 | 7.2 倍 |

### 答案质量评估

| 压缩比例 | 答案相似度 | 可接受度 |
|----------|-----------|----------|
| 0.5（2倍） | 0.95 | ✅ 完全可接受 |
| 0.3（3倍） | 0.88 | ✅ 可接受 |
| 0.1（10倍） | 0.75 | ⚠️ 可能丢失关键信息 |

## 最佳实践

1. **先测试，再上线**：用小样本测试压缩效果
2. **监控压缩率**：记录压缩前后 token 数
3. **保护关键信息**：提取数字、日期、实体
4. **A/B 测试**：50% 流量用压缩，对比效果

## 总结

核心结论：
1. **上下文压缩能节省 70-90% token 成本**
2. **LLMLingua 是中文场景首选**
3. **混合压缩效果最好**
4. **压缩比例 0.2-0.4 最佳**

---

**作者**: 小七
**发布时间**: 2026-03-25
**分类**: Token Optimization / Context Compression
