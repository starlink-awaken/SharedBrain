import logging
import time
from dataclasses import dataclass, field
from typing import Any

_log = logging.getLogger(__name__)


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity_Organ ≡ Security_System
# 内涵 ≝ {Scan, Detect, Heal, Protect}
# 外延 ≝ {i | i ∈ D-Immunity ∧ protects(i, System)}
# 功能 ⊢ {ScanThreats, DetectViolations, HealSystem}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Authority: docs/task/20260302-architecture_evolution/IMPLEMENTATION_PLAN.md
Layer: L3
Summary: 'AuditResult: 审计结果数据结构，供三层审计器共用'
---
"""
# 📋 审计结果数据结构 (AuditResult)
# 职责: 定义统一的审计结果格式，供 SyntaxAuditor、SemanticAuditor、BehavioralAuditor 共用


@dataclass
class AuditError:
    """单个审计错误条目"""

    file: str  # 文件路径（相对路径）
    error: str  # 错误描述
    line: int | None = None  # 行号（可选）
    column: int | None = None  # 列号（可选）
    severity: str = "error"  # error | warning | info

    def to_dict(self) -> dict[str, Any]:
        return {
            "file": self.file,
            "error": self.error,
            "line": self.line,
            "column": self.column,
            "severity": self.severity,
        }


@dataclass
class AuditResult:
    """
    审计结果。

    status: "passed" | "failed" | "skipped"
    layer:  "syntax" | "semantic" | "behavioral"
    errors: 错误列表（status="failed" 时非空）
    """

    status: str  # passed | failed | skipped
    layer: str  # syntax | semantic | behavioral
    errors: list[AuditError] = field(default_factory=list)
    warnings: list[AuditError] = field(default_factory=list)
    message: str = ""  # 摘要信息
    duration_ms: float = 0.0  # 审计耗时（毫秒）
    audited_files: list[str] = field(default_factory=list)  # 已审计文件列表
    timestamp: float = field(default_factory=time.time)

    @property
    def passed(self) -> bool:
        return self.status == "passed"

    @property
    def failed(self) -> bool:
        return self.status == "failed"

    @property
    def error_count(self) -> int:
        return len(self.errors)

    @property
    def warning_count(self) -> int:
        return len(self.warnings)

    def add_error(
        self,
        file: str,
        error: str,
        line: int | None = None,
        column: int | None = None,
        severity: str = "error",
    ) -> None:
        """添加审计错误"""
        self.errors.append(
            AuditError(file=file, error=error, line=line, column=column, severity=severity)
        )
        if self.status == "passed":
            self.status = "failed"

    def add_warning(self, file: str, warning: str, line: int | None = None) -> None:
        """添加审计警告（不影响 status）"""
        self.warnings.append(AuditError(file=file, error=warning, line=line, severity="warning"))

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "layer": self.layer,
            "errors": [e.to_dict() for e in self.errors],
            "warnings": [w.to_dict() for w in self.warnings],
            "message": self.message,
            "duration_ms": self.duration_ms,
            "audited_files": self.audited_files,
            "timestamp": self.timestamp,
            "error_count": self.error_count,
            "warning_count": self.warning_count,
        }

    @classmethod
    def make_passed(cls, layer: str, message: str = "", **kwargs) -> "AuditResult":
        return cls(status="passed", layer=layer, message=message, **kwargs)

    @classmethod
    def make_failed(cls, layer: str, message: str = "", **kwargs) -> "AuditResult":
        return cls(status="failed", layer=layer, message=message, **kwargs)

    @classmethod
    def make_skipped(cls, layer: str, message: str = "已跳过", **kwargs) -> "AuditResult":
        return cls(status="skipped", layer=layer, message=message, **kwargs)
