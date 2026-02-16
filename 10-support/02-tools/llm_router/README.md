---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 10-support/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
---

# LLM Router Tool

一个简单、易用的LLM API路由器，支持多个免费LLM提供商的无缝切换。

## 特性

- ✅ **统一接口**: 一个API调用所有provider
- ✅ **智能路由**: 自动选择最优provider（成本/性能/可用性）
- ✅ **自动切换**: 失败时自动切换到备用provider
- ✅ **限流管理**: 自动追踪和管理每个provider的使用限额
- ✅ **错误重试**: 内置指数退避重试机制
- ✅ **零依赖**: 只使用Python标准库

## 支持的Provider

| Provider | 免费额度 | 主要模型 | API格式 |
|---------|---------|---------|---------|
| **Cerebras** | 14,400 req/day | llama-3.3-70b, llama-3.1-70b | OpenAI兼容 |
| **Groq** | 1,000-14,400 req/day | llama-3.3-70b-versatile, llama-3.1-8b-instant | OpenAI兼容 |
| **Cloudflare Workers AI** | 10,000 neurons/day | @cf/meta/llama-3.3-70b-instruct | 自定义格式 |
| **Baseten** | $30试用 | llama-3.3-70b-instruct, gpt-3.5-turbo | OpenAI兼容 |

## 快速开始

### 1. 安装

无需安装依赖，直接使用：

```bash
cd /path/to/SharedBrain/10-support/02-tools/llm-router
```

### 2. 配置API Keys

**方式1: 环境变量（推荐）**

```bash
export CEREBRAS_API_KEY="your_cerebras_key"
export GROQ_API_KEY="your_groq_key"
export CLOUDFLARE_API_KEY="your_cloudflare_key"
export CLOUDFLARE_ACCOUNT_ID="your_account_id"
export BASETEN_API_KEY="your_baseten_key"
```

**方式2: 配置文件**

创建 `config.yaml`:

```yaml
providers:
  cerebras:
    api_key: "your_cerebras_key"
    enabled: true
    daily_limit: 14400

  groq:
    api_key: "your_groq_key"
    enabled: true
    daily_limit: 1000

  cloudflare:
    api_key: "your_cloudflare_key"
    account_id: "your_account_id"
    enabled: true
    daily_limit: 10000

  baseten:
    api_key: "your_baseten_key"
    enabled: true
    credits: 30

router:
  strategy: cost  # cost/performance/availability/random
```

### 3. 基础使用

```python
from llm_router import LLMClient

# 创建客户端（自动加载配置）
client = LLMClient()

# 单轮聊天
response = client.chat("你好，请介绍一下自己")
print(response)
```

## 使用示例

### 单轮聊天

```python
from llm_router import LLMClient

client = LLMClient()
response = client.chat("什么是量子计算？")
print(response)
```

### 多轮对话

```python
from llm_router import LLMClient

client = LLMClient()

messages = [
    {"role": "user", "content": "我想学习Python"},
    {"role": "assistant", "content": "很好！你想从哪里开始？"},
    {"role": "user", "content": "推荐一些学习资源"},
]

response = client.chat_history(messages)
print(response)
```

### 获取详细信息

```python
from llm_router import LLMClient

client = LLMClient()

result = client.chat_with_details("解释什么是人工智能")

print(f"响应: {result['content']}")
print(f"Provider: {result['provider']}")
print(f"模型: {result['model']}")
print(f"Tokens: {result['tokens_used']}")
print(f"延迟: {result['latency']:.2f}秒")
```

### 指定Provider

```python
from llm_router import LLMClient

client = LLMClient()

# 强制使用Groq
groq_client = client.with_provider("groq")
response = groq_client.chat("你好")
print(response)
```

### 指定路由策略

```python
from llm_router import LLMClient

client = LLMClient()

# 性能优先策略
perf_client = client.with_strategy("performance")
response = perf_client.chat("快速计算 12345 * 67890")
print(response)
```

### 查看可用模型

```python
from llm_router import LLMClient

client = LLMClient()
models = client.get_available_models()

for provider, model_list in models.items():
    print(f"{provider}: {model_list}")
```

### 查看使用统计

```python
from llm_router import LLMClient

client = LLMClient()

# 发送一些请求...
client.chat("测试1")
client.chat("测试2")

stats = client.get_stats()
for provider, stat in stats.items():
    print(f"{provider}: {stat['request_count']} 请求, {stat['total_tokens']} tokens")
```

## 高级功能

### 直接使用LLMRouter

```python
from llm_router import LLMRouter

router = LLMRouter()

# 使用router
response = router.chat("你好", model="llama-3.3-70b")
print(response['content'])

# 指定provider
response = router.chat(
    "你好",
    model="llama-3.3-70b",
    provider="groq"
)

# 自定义参数
response = router.chat(
    "用简短语言解释AI",
    model="llama-3.3-70b",
    temperature=0.3,
    max_tokens=200
)
```

### 自定义配置

```python
from llm_router import LLMRouter, LLMClient

# 方式1: 使用配置文件
client = LLMClient(config_path="/path/to/config.yaml")

# 方式2: 创建自定义router并传递给client
router = LLMRouter(config_path="/path/to/config.yaml")
client = LLMClient(router=router)
```

### 错误处理

```python
from llm_router import LLMClient
from llm_router.providers.base import RateLimitError, ProviderError

client = LLMClient()

try:
    response = client.chat("测试")
except RateLimitError as e:
    print(f"限流: {e}")
    # 等待或切换provider
except ProviderError as e:
    print(f"Provider错误: {e}")
    # 检查配置或重试
```

## 路由策略

| 策略 | 说明 |
|-----|------|
| **cost** | 成本最优（默认），选择使用量最少的provider |
| **performance** | 性能最优，选择历史延迟最低的provider |
| **availability** | 可用性最优，选择成功率最高的provider |
| **random** | 随机选择 |

## 配置参考

### Provider配置

```yaml
providers:
  cerebras:
    name: "cerebras"  # provider名称
    base_url: "https://api.cerebras.ai/v1"  # API基础URL
    api_key: "your_key"  # API Key（必需）
    enabled: true  # 是否启用
    daily_limit: 14400  # 每日请求限制
    token_limit: null  # 每日token限制
    credits: null  # 信用额度
    timeout: 30  # 请求超时时间（秒）
```

### Router配置

```yaml
router:
  strategy: "cost"  # 路由策略: cost/performance/availability/random
```

## 示例代码

查看 `examples/` 目录：

- `basic_usage.py`: 基础使用示例
- `advanced_usage.py`: 高级使用示例

运行示例：

```bash
cd examples
python basic_usage.py
python advanced_usage.py
```

## API参考

### LLMClient

主要类，提供最简化的调用接口。

#### 方法

- `chat(prompt, model=None, **kwargs)`: 单轮聊天
- `chat_history(messages, model=None, **kwargs)`: 多轮对话
- `chat_with_details(prompt, model=None, **kwargs)`: 单轮聊天（返回详细信息）
- `chat_history_with_details(messages, model=None, **kwargs)`: 多轮对话（返回详细信息）
- `with_provider(provider_name)`: 创建使用指定provider的客户端
- `with_strategy(strategy)`: 创建使用指定路由策略的客户端
- `get_stats()`: 获取使用统计
- `get_available_models()`: 获取可用模型

### LLMRouter

路由器核心类。

#### 方法

- `chat(prompt, model=None, provider=None, strategy=None, **kwargs)`: 聊天
- `chat_completion(messages, model=None, provider=None, strategy=None, **kwargs)`: 聊天补全
- `route(model, strategy)`: 根据策略选择provider
- `get_stats()`: 获取所有provider的统计
- `get_available_models()`: 获取所有provider的可用模型

## 常见问题

### Q: 如何获取API Key？

- **Cerebras**: https://cloud.cerebras.ai/
- **Groq**: https://console.groq.com/
- **Cloudflare Workers AI**: https://dash.cloudflare.com/
- **Baseten**: https://www.baseten.co/

### Q: 支持流式输出吗？

当前版本不支持，未来版本会添加`stream`参数。

### Q: 如何自定义provider？

继承 `BaseProvider` 类并实现 `chat()` 和 `get_available_models()` 方法。查看 `providers/base.py` 了解更多细节。

### Q: 支持哪些模型？

每个provider支持不同的模型，使用 `client.get_available_models()` 查看完整列表。

## 许可证

本工具是SharedBrain项目的一部分。

## 贡献

欢迎提交Issue和Pull Request！

## 相关链接

- [SharedBrain](https://github.com/your-org/SharedBrain)
- [Cerebras API文档](https://docs.cerebras.ai/)
- [Groq API文档](https://console.groq.com/docs)
- [Cloudflare Workers AI文档](https://developers.cloudflare.com/workers-ai/)
- [Baseten API文档](https://docs.baseten.co/)
