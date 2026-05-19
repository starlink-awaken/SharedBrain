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
# Exceptions ≡ Module
# 内涵 ≝ {Exceptions}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Exceptions)}
# 功能 ⊢ {Init_Exceptions, Execute_Exceptions, Validate_Exceptions}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: active
# ---
"""
自定义异常类定义

定义D_KnowledgeIntegration使用的所有自定义异常。
"""



class KnowledgeIntegrationError(Exception):
    """知识集成基础异常"""

    def __init__(self, message: str, error_code: str | None = None) -> None:
        self.message = message
        self.error_code = error_code or "KNOWLEDGE_INTEGRATION_ERROR"
        super().__init__(message)


class QueryError(KnowledgeIntegrationError):
    """知识查询错误"""

    def __init__(self, message: str, query: str | None = None) -> None:
        self.query = query
        super().__init__(message, "QUERY_ERROR")


class FreshnessError(KnowledgeIntegrationError):
    """时效性管理错误"""

    def __init__(self, message: str, subject: str | None = None) -> None:
        self.subject = subject
        super().__init__(message, "FRESHNESS_ERROR")


class PatternExtractionError(KnowledgeIntegrationError):
    """模式提取错误"""

    def __init__(self, message: str, pattern_type: str | None = None) -> None:
        self.pattern_type = pattern_type
        super().__init__(message, "PATTERN_EXTRACTION_ERROR")


class ValidationError(KnowledgeIntegrationError):
    """验证错误"""

    def __init__(self, message: str, validation_type: str | None = None) -> None:
        self.validation_type = validation_type
        super().__init__(message, "VALIDATION_ERROR")


class ConfigurationError(KnowledgeIntegrationError):
    """配置错误"""

    def __init__(self, message: str, config_key: str | None = None) -> None:
        self.config_key = config_key
        super().__init__(message, "CONFIGURATION_ERROR")
