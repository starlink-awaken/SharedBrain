---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# D-Harvest 嵌入模块

SharedBrain D-Harvest 的文本嵌入生成模块，支持多种后端提供商。

## 功能特性

- **OpenAI 提供商**: 使用 OpenAI API 生成高质量嵌入 (text-embedding-3-small/large)
- **本地提供商**: 使用 sentence-transformers 本地模型，无需网络
- **模拟提供商**: 确定性伪随机嵌入，适合测试
- **自动回退**: 真实提供商失败时自动降级到模拟

## 安装依赖

### 基础依赖（已包含）
```bash
pip install numpy
```

### OpenAI 提供商
```bash
pip install openai
```

### 本地提供商
```bash
pip install sentence-transformers
```

或使用项目依赖文件：
```bash
pip install -r requirements/memory.txt
```

## 配置方式

### 环境变量配置

```bash
# 必需：OpenAI API Key（使用 OpenAI 提供商时）
export OPENAI_API_KEY="sk-..."

# 可选：指定提供商类型 (openai, local, mock, fallback, auto)
export EMBEDDING_PROVIDER_TYPE="auto"

# 可选：指定模型名称
export EMBEDDING_MODEL="text-embedding-3-small"

# 可选：指定嵌入维度
export EMBEDDING_DIMENSION="1536"
```

### 代码配置

```python
from organs.D_Harvest.embeddings import create_provider
from organs.D_Harvest.integration.vector_sync import VectorSyncManager

# 方式1：自动检测最佳提供商
provider = create_provider()

# 方式2：强制指定提供商
provider = create_provider(provider_type="openai")
provider = create_provider(provider_type="local")
provider = create_provider(provider_type="mock")

# 方式3：详细配置
provider = create_provider(
    provider_type="openai",
    api_key="sk-...",
    model="text-embedding-3-large",
    dimension=3072,
)

# 方式4：通过 VectorSyncManager 配置
manager = VectorSyncManager(
    provider_type="openai",
    provider_config={
        "api_key": "sk-...",
        "model": "text-embedding-3-small",
        "dimension": 1536,
    }
)
```

## 使用示例

### 基本使用

```python
import asyncio
from organs.D_Harvest.embeddings import create_provider

async def main():
    # 自动检测最佳可用提供商
    provider = create_provider()
    
    # 生成嵌入
    texts = [
        "SharedBrain 是一个去中心化知识网络",
        "文本嵌入用于语义搜索",
    ]
    embeddings = await provider.embed(texts)
    
    print(f"Generated {len(embeddings)} embeddings")
    print(f"Dimension: {len(embeddings[0])}")

asyncio.run(main())
```

### 在 VectorSyncManager 中使用

```python
import asyncio
from organs.D_Harvest.integration.vector_sync import VectorSyncManager

async def main():
    # 使用 OpenAI 提供商
    manager = VectorSyncManager(
        provider_type="openai",
        provider_config={
            "model": "text-embedding-3-small",
        }
    )
    
    # 同步待处理的知识条目
    result = await manager.sync_pending_items(limit=100)
    print(f"Synced: {result.synced_count}, Failed: {result.failed_count}")

asyncio.run(main())
```

### 使用本地模型（离线）

```python
from organs.D_Harvest.embeddings import create_provider

# 使用本地 sentence-transformers 模型
provider = create_provider(provider_type="local")

# 或使用特定模型
provider = create_provider(
    provider_type="local",
    model="all-mpnet-base-v2",  # 更高质量，768维
)
```

### 使用 Fallback 提供商（推荐用于生产）

```python
from organs.D_Harvest.embeddings import FallbackEmbeddingProvider

# 自动尝试真实提供商，失败时回退到 Mock
provider = FallbackEmbeddingProvider(dimension=1536)

# 查看当前使用的提供商
print(provider.get_active_provider())  # "openai", "local", 或 "mock"
```

## 提供商对比

| 提供商 | 维度 | 质量 | 速度 | 网络 | 适用场景 |
|--------|------|------|------|------|----------|
| OpenAI (small) | 1536 | 高 | 快 | 需要 | 生产环境，高质量需求 |
| OpenAI (large) | 3072 | 很高 | 中等 | 需要 | 需要最佳质量 |
| Local (MiniLM) | 384 | 中 | 很快 | 不需要 | 离线，隐私敏感，快速原型 |
| Local (MPNet) | 768 | 中高 | 中等 | 不需要 | 离线，更好质量 |
| Mock | 可配置 | 无 | 极快 | 不需要 | 测试，演示 |

## 环境配置示例

### 开发环境
```bash
# 使用 Mock 提供商，无需外部依赖
export EMBEDDING_PROVIDER_TYPE="mock"
export EMBEDDING_DIMENSION="1536"
```

### 生产环境（OpenAI）
```bash
# 使用 OpenAI API
export OPENAI_API_KEY="sk-..."
export EMBEDDING_PROVIDER_TYPE="openai"
export EMBEDDING_MODEL="text-embedding-3-small"
export EMBEDDING_DIMENSION="1536"
```

### 生产环境（本地模型）
```bash
# 使用本地模型，无需网络
export EMBEDDING_PROVIDER_TYPE="local"
export EMBEDDING_DIMENSION="384"
```

### 生产环境（自动回退）
```bash
# 优先使用 OpenAI，失败时回退到 Local，最后 Mock
export OPENAI_API_KEY="sk-..."
export EMBEDDING_PROVIDER_TYPE="fallback"
export EMBEDDING_DIMENSION="1536"
```

## API 参考

### create_provider 函数

```python
def create_provider(
    provider_type: str | None = None,  # "openai", "local", "mock", "fallback"
    dimension: int | None = None,
    api_key: str | None = None,
    model: str | None = None,
) -> EmbeddingProvider
```

### VectorSyncManager 配置

```python
VectorSyncManager(
    provider_type: str | None = None,      # 提供商类型
    provider_config: dict | None = None,   # 提供商配置
    batch_size: int = 50,                  # 批处理大小
    # ... 其他参数
)
```

### EmbeddingProvider 接口

```python
class EmbeddingProvider:
    @property
    def dimension(self) -> int:
        """返回嵌入向量维度"""
        
    async def embed(self, texts: list[str]) -> list[list[float]]:
        """将文本列表转换为嵌入向量"""
```

## 故障排查

### ImportError: openai
```bash
pip install openai
```

### ImportError: sentence-transformers
```bash
pip install sentence-transformers
```

### OpenAI API 错误
- 检查 `OPENAI_API_KEY` 环境变量
- 确认 API Key 有可用额度
- 检查网络连接

### 本地模型下载慢
```python
# 设置镜像源
export HF_ENDPOINT=https://hf-mirror.com
```

## 测试

```bash
# 运行嵌入模块测试
python -m pytest tests/unit/organs/D_Harvest/test_embeddings.py -v
```
