from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

# ---
# domain: D-Harvest
# layer: embeddings
# status: active
# ---

"""
D-Harvest 嵌入模块

提供统一的文本嵌入生成接口，支持多种后端提供商。

支持的提供商:
- OpenAIEmbeddingProvider: OpenAI API (text-embedding-3-small)
- LocalEmbeddingProvider: 本地模型 (sentence-transformers)
- MockEmbeddingProvider: 模拟实现（测试/降级模式）

使用示例:
    from organs.D_Harvest.embeddings import create_provider

    # 自动检测最佳提供商
    provider = create_provider()
    embeddings = await provider.embed(["文本1", "文本2"])
"""

import logging
import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .providers import EmbeddingProvider

_log = logging.getLogger(__name__)

# 导出主要类和函数
from .providers import (
    EmbeddingProvider,
    FallbackEmbeddingProvider,
    LocalEmbeddingProvider,
    MockEmbeddingProvider,
    OpenAIEmbeddingProvider,
)

__all__ = [
    "EmbeddingProvider",
    "MockEmbeddingProvider",
    "OpenAIEmbeddingProvider",
    "LocalEmbeddingProvider",
    "FallbackEmbeddingProvider",
    "create_provider",
    "get_default_dimension",
]

# 默认配置
DEFAULT_DIMENSION = 1536
DEFAULT_OPENAI_MODEL = "text-embedding-3-small"
DEFAULT_LOCAL_MODEL = "all-MiniLM-L6-v2"


def get_default_dimension() -> int:
    """获取默认嵌入维度"""
    return int(os.getenv("EMBEDDING_DIMENSION", DEFAULT_DIMENSION))


def create_provider(
    provider_type: str | None = None,
    dimension: int | None = None,
    api_key: str | None = None,
    model: str | None = None,
) -> EmbeddingProvider:
    """
    创建嵌入提供商实例

    自动检测和配置最佳可用提供商。优先级:
    1. OpenAI (需要 OPENAI_API_KEY)
    2. Local sentence-transformers (需要安装 sentence-transformers)
    3. Mock (始终可用，降级方案)

    Args:
        provider_type: 强制指定提供商类型 ('openai', 'local', 'mock', 'fallback')
        dimension: 嵌入维度（默认从环境变量或1536）
        api_key: OpenAI API Key（默认从 OPENAI_API_KEY 环境变量）
        model: 模型名称（默认从 EMBEDDING_MODEL 或提供商默认值）

    Returns:
        配置好的嵌入提供商实例

    Raises:
        ValueError: 指定了未知的提供商类型
    """
    dimension = dimension or get_default_dimension()

    # 如果指定了类型，按类型创建
    if provider_type:
        provider_type = provider_type.lower()
        if provider_type == "openai":
            return OpenAIEmbeddingProvider(
                api_key=api_key,
                model=model or os.getenv("EMBEDDING_MODEL", DEFAULT_OPENAI_MODEL),
                dimension=dimension,
            )
        elif provider_type == "local":
            return LocalEmbeddingProvider(
                model_name=model or DEFAULT_LOCAL_MODEL,
                dimension=dimension,
            )
        elif provider_type == "mock":
            return MockEmbeddingProvider(dimension=dimension)
        elif provider_type == "fallback":
            return FallbackEmbeddingProvider(dimension=dimension)
        else:
            raise ValueError(f"Unknown provider type: {provider_type}")

    # 自动检测最佳提供商
    # 1. 尝试 OpenAI
    openai_key = api_key or os.getenv("OPENAI_API_KEY")
    if openai_key:
        _log.info("[Embeddings] Using OpenAI provider")
        return OpenAIEmbeddingProvider(
            api_key=openai_key,
            model=model or os.getenv("EMBEDDING_MODEL", DEFAULT_OPENAI_MODEL),
            dimension=dimension,
        )

    # 2. 尝试本地模型
    try:
        provider = LocalEmbeddingProvider(
            model_name=model or DEFAULT_LOCAL_MODEL,
            dimension=dimension,
        )
        _log.info("[Embeddings] Using Local (sentence-transformers) provider")
        return provider
    except ImportError:
        _log.debug("[Embeddings] sentence-transformers not available")
    except RuntimeError as e:
        _log.debug(f"[Embeddings] Local provider initialization failed: {e}")

    # 3. 使用 Fallback（尝试真实提供商，失败时用 Mock）
    _log.warning("[Embeddings] No real provider available, using fallback (real -> mock)")
    return FallbackEmbeddingProvider(dimension=dimension)
