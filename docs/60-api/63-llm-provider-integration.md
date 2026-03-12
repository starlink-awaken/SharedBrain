---
Type: Document
Status: ACTIVE
Layer: L3
Authority: organs/D-Execution/organs/llm/provider.py
Owner: "@Prime"
Created: 2026-06-18
Version: 1.0.0
Summary: LLM Provider 集成指南 — ABC 接口、所有字段、四 Provider 对比、ToolRegistry 工具调用流程
Tags:
  - llm
  - provider
  - anthropic
  - openai
  - gemini
  - tool-calling
  - api
---

# LLM Provider 集成指南

> B-OS 通过统一的 `LLMProvider` ABC 层对接多个大模型服务，支持自动故障转移、
> 统一 token 计数和工具调用抽象。上层代码无需感知底层是 Anthropic、OpenAI 还是 Gemini。

---

## 1. LLMProvider ABC 接口

所有具体 Provider 必须实现以下抽象接口（`organs/D-Execution/organs/llm/provider.py`）：

```python
class LLMProvider(ABC):
    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Provider 唯一名称，小写，如 'anthropic', 'openai', 'gemini', 'mock'"""

    @property
    @abstractmethod
    def available_models(self) -> list[str]:
        """此 Provider 支持的模型列表"""

    @abstractmethod
    def is_available(self) -> bool:
        """True 当且仅当 API Key 已配置且 Provider 可用"""

    @abstractmethod
    def generate(self, request: LLMRequest) -> LLMResponse:
        """同步执行推理，返回统一 LLMResponse"""

    def estimate_tokens(self, text: str) -> int:
        """粗估 token 数：len(text) // 4（英文/中文混合适用）"""
```

---

## 2. LLMRequest — 请求字段

```python
@dataclass
class LLMRequest:
    prompt: str                          # 用户输入（必填）
    system: str = ""                     # 系统提示词
    model: str = ""                      # 指定模型；留空由 Provider 选默认
    max_tokens: int = 4096               # 最大生成 token 数
    temperature: float = 0.7             # 采样温度 [0.0, 1.0]
    context: list[dict] = field(...)     # 多轮对话历史，格式: [{"role": "user", "content": "..."}]
    tools: list[ToolSchema] | None = None          # 可用工具列表（启用工具调用）
    tool_results: list[ToolResult] | None = None   # 上一轮工具调用结果（反馈给 LLM）
```

| 字段 | 类型 | 默认 | 说明 |
|------|------|------|------|
| `prompt` | `str` | — | 当前轮用户输入，必填 |
| `system` | `str` | `""` | 系统角色说明，设定 LLM 行为 |
| `model` | `str` | `""` | 指定模型标识符；空字符串使用 Provider 默认 |
| `max_tokens` | `int` | `4096` | 生成 token 上限，超限后截断 |
| `temperature` | `float` | `0.7` | 0 = 确定性，1 = 高多样性 |
| `context` | `list[dict]` | `[]` | OpenAI Messages 格式的历史上下文 |
| `tools` | `list[ToolSchema] \| None` | `None` | 若设置，Provider 可返回工具调用请求 |
| `tool_results` | `list[ToolResult] \| None` | `None` | 工具执行结果，用于多轮工具交互 |

---

## 3. LLMResponse — 响应字段

```python
@dataclass
class LLMResponse:
    content: str                         # LLM 生成的文本内容
    model: str                           # 实际使用的模型标识符
    provider: str                        # Provider 名称（如 "anthropic"）
    input_tokens: int = 0                # 输入 token 数（计费参考）
    output_tokens: int = 0               # 输出 token 数（计费参考）
    finish_reason: str = "stop"          # 停止原因: "stop" | "length" | "tool_use" | "error"
    metadata: dict = field(...)          # Provider 自定义扩展字段
    tool_calls: list[ToolCall] | None = None  # LLM 请求调用的工具（若有）
```

| 字段 | 类型 | 说明 |
|------|------|------|
| `content` | `str` | 文本输出；工具调用时可能为空 |
| `model` | `str` | 实际使用的模型（与请求中 model 可能不同） |
| `provider` | `str` | 执行推理的 Provider 名称 |
| `input_tokens` | `int` | 输入 token 数，用于成本统计 |
| `output_tokens` | `int` | 输出 token 数，用于成本统计 |
| `finish_reason` | `str` | `"stop"` 正常结束，`"length"` 被 max_tokens 截断，`"tool_use"` 需调用工具 |
| `metadata` | `dict` | Provider 特有字段（如 Anthropic stop_sequence） |
| `tool_calls` | `list[ToolCall] \| None` | LLM 请求的工具调用列表（工具调用流程中使用） |

**计算属性：**
```python
response.total_tokens  # input_tokens + output_tokens
```

---

## 4. 四 Provider 对比

| 特性 | Anthropic | OpenAI | Gemini | Mock |
|------|-----------|--------|--------|------|
| **环境变量** | `ANTHROPIC_API_KEY` | `OPENAI_API_KEY` | `GOOGLE_API_KEY` | 不需要 |
| **默认模型** | `claude-3-5-sonnet-20241022` | `gpt-4o` | `gemini-1.5-pro` | `mock-1` |
| **工具调用** | ✅ (tool_use) | ✅ (function_calling) | ✅ (function_declarations) | ❌ |
| **流式输出** | 计划中 | 计划中 | 计划中 | N/A |
| **上下文窗口** | 200K tokens | 128K tokens | 1M tokens | 无限制 |
| **is_available()** | 检查 API Key + 包导入 | 检查 API Key + 包导入 | 检查 API Key + 包导入 | 始终 True |
| **适用场景** | 生产推理、复杂推理 | GPT 系列任务 | 超长上下文 | 单元测试 |

---

## 5. 配置方式：环境变量

```bash
# Anthropic
export ANTHROPIC_API_KEY="sk-ant-..."

# OpenAI
export OPENAI_API_KEY="sk-..."

# Google Gemini
export GOOGLE_API_KEY="AIza..."
```

> **安全提示**：永远不要将 API Key 写入代码或 Git 仓库。
> 生产环境推荐通过 Kubernetes Secret 或 `.env` 文件（已加入 `.gitignore`）注入。

---

## 6. 通过 LLMProviderFactory 获取最佳可用 Provider

`LLMProviderFactory` 按优先级链（Anthropic → OpenAI → Gemini → Mock）自动选择首个
`is_available()` 为 True 的 Provider。

```python
from organs.D_Execution.organs.llm.provider_factory import LLMProviderFactory
from organs.D_Execution.organs.llm.provider import LLMRequest

# 方式 1：获取最佳可用 Provider（推荐）
factory = LLMProviderFactory()
provider = factory.get_best_available()

if provider is None:
    raise RuntimeError("No LLM provider available — check API keys")

request = LLMRequest(
    prompt="用一句话解释相对论",
    system="你是物理学教授，面向高中生",
    max_tokens=200,
    temperature=0.5,
)
response = provider.generate(request)
print(f"[{response.provider}/{response.model}] {response.content}")
print(f"Tokens: {response.input_tokens} in / {response.output_tokens} out")
```

```python
# 方式 2：指定 Provider 名称
provider = factory.get_provider("anthropic")
if provider and provider.is_available():
    response = provider.generate(request)
```

```python
# 方式 3：列出所有已注册 Provider
names = factory.list_providers()  # ["anthropic", "openai", "gemini", "mock"]
available = [n for n in names if factory.get_provider(n).is_available()]
print(f"可用 Provider: {available}")
```

---

## 7. ToolRegistry 工具调用流程

`ToolRegistry`（`organs/D-Execution/organs/tool_registry.py`）提供工具的注册、格式转换和安全调用。

### 7.1 核心数据结构

```python
@dataclass
class ToolSchema:
    name: str                            # 工具唯一名称
    description: str                     # 工具功能描述（LLM 读取此字段决定何时调用）
    parameters: list[ParameterSchema]    # 参数定义列表

@dataclass
class ToolCall:
    tool_name: str                       # 要调用的工具名称
    tool_use_id: str                     # 本次调用唯一 ID（由 LLM 生成）
    arguments: dict[str, Any]            # LLM 提供的参数

@dataclass
class ToolResult:
    tool_use_id: str                     # 与 ToolCall.tool_use_id 对应
    content: str                         # 工具执行结果（字符串）
    is_error: bool = False               # True 表示执行时发生错误
```

### 7.2 注册工具

```python
from organs.D_Execution.organs.tool_registry import ToolRegistry, ToolSchema, ParameterSchema

registry = ToolRegistry()

# 注册一个天气查询工具
registry.register_tool(
    schema=ToolSchema(
        name="get_weather",
        description="查询指定城市的当前天气",
        parameters=[
            ParameterSchema(name="city", type="string", description="城市名称", required=True),
            ParameterSchema(name="unit", type="string", description="温度单位", required=False,
                           enum=["celsius", "fahrenheit"], default="celsius"),
        ],
    ),
    handler=lambda city, unit="celsius": f"{city}: 22°{'C' if unit == 'celsius' else 'F'}, 晴",
)
```

### 7.3 多轮工具调用完整流程

```python
from organs.D_Execution.organs.llm.provider_factory import LLMProviderFactory
from organs.D_Execution.organs.llm.provider import LLMRequest
from organs.D_Execution.organs.tool_registry import ToolRegistry, ToolResult

factory = LLMProviderFactory()
provider = factory.get_best_available()
registry = ToolRegistry()
# ... 注册工具（见 7.2）...

tools = registry.get_all_schemas()

# 第一轮：发送带工具定义的请求
response = provider.generate(LLMRequest(
    prompt="北京今天天气怎么样？",
    tools=tools,
))

# LLM 返回工具调用请求
if response.finish_reason == "tool_use" and response.tool_calls:
    tool_results: list[ToolResult] = []
    for call in response.tool_calls:
        result = registry.invoke(call)          # 安全调用，异常被捕获为 is_error=True
        tool_results.append(result)

    # 第二轮：将工具结果反馈给 LLM
    final_response = provider.generate(LLMRequest(
        prompt="北京今天天气怎么样？",
        tools=tools,
        tool_results=tool_results,
        context=[{"role": "assistant", "content": response.content or ""}],
    ))
    print(final_response.content)
    # "北京今天天气晴朗，气温 22°C。"
```

### 7.4 格式适配

`ToolSchema` 支持自动转换为各 Provider 的格式：

```python
schema.to_anthropic_format()   # → {"name": ..., "description": ..., "input_schema": {...}}
schema.to_openai_format()      # → {"type": "function", "function": {"name": ..., "parameters": {...}}}
```

---

## 8. 错误处理

| 场景 | 行为 |
|------|------|
| API Key 未配置 | `is_available()` 返回 `False`，Factory 跳过此 Provider |
| 网络超时 | Provider 抛出异常，WorkerPool 捕获为 `{"status": "error", "error": "..."}` |
| `finish_reason = "length"` | 输出被截断，适当增大 `max_tokens` |
| 工具执行异常 | `ToolRegistry.invoke()` 捕获异常，返回 `ToolResult(is_error=True, content=str(e))` |
| 所有 Provider 不可用 | `factory.get_best_available()` 返回 `None`；调用方应显式检查 |

---

## 9. 单元测试建议

使用 `MockLLMProvider` 实现无需 API Key 的快速测试：

```python
from organs.D_Execution.organs.llm.provider import MockLLMProvider, LLMRequest

def test_llm_pipeline():
    provider = MockLLMProvider()
    assert provider.is_available()

    response = provider.generate(LLMRequest(prompt="测试输入"))
    assert response.content.startswith("[MOCK]")
    assert response.provider == "mock"
    assert response.total_tokens > 0
```
