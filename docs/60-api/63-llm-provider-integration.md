---
Type: Document
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Layer: L3
Authority: organs/D-Execution/organs/llm/provider.py
Created: 2026-06-18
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
