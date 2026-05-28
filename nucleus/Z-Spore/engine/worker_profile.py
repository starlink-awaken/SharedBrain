"""

---

Type: Framework

Status: ACTIVE

Version: 2.0.0

Owner: '@Kiro'

Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md

Layer: L2

Constraint: "[!!] CONFIGURATION_DRIVEN"

Source: D-Excretion/data/worker.py (RFC-20260216-DYNAMIC-WORKER)

---

"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# 🎭 Worker Profile Models (Worker 配置模型)
# 职责: 定义 Worker 的配置结构和验证规则
# 基于: RFC-20260216-DYNAMIC-WORKER (Board 4/4 票通过)
import logging
from enum import StrEnum
from typing import Any

# Pydantic is intentional: provides declarative validation, serialization, and
# open-schema extensibility (extra="allow") needed for runtime worker profile
# overrides.  No circular import issues detected; safe to keep.
from pydantic import BaseModel, Field

_log = logging.getLogger(__name__)


class PlatformType(StrEnum):
    """平台类型"""

    IDE = "IDE"
    CLI = "CLI"
    PLUGIN = "PLUGIN"
    ASYNC = "ASYNC"
    CHAT = "CHAT"
    MOBILE = "MOBILE"
    ANY = "ANY"


class Layer(StrEnum):
    """层级"""

    L0 = "L0"
    L1 = "L1"
    L2 = "L2"
    L3 = "L3"
    L4 = "L4"


class PermissionLevel(StrEnum):
    """权限级别"""

    OWN = "OWN"  # 完全控制
    GRD = "GRD"  # guard 保护
    OPR = "OPR"  # 操作权限
    CTR = "CTR"  # 控制权限
    RDR = "RDR"  # 只读


class BaseWorkerProfile(BaseModel):
    """基础 Worker Profile - 所有 Worker 的父类"""

    model_config = {"use_enum_values": True, "extra": "allow"}

    # ===== 元数据 =====
    worker_id: str = Field(description="Worker 唯一标识")
    role_type: str = Field(default="worker")
    layer: Layer = Field(default=Layer.L3)
    version: str = Field(default="1.0")
    status: str = Field(default="ACTIVE")

    # ===== 身份属性 =====
    platform_type: PlatformType = Field(default=PlatformType.ANY)
    carrier: str | None = Field(default=None)
    trust_score: int = Field(default=50, ge=0, le=100)

    # ===== 权限配置 =====
    can_access: str = Field(default="L3-L4/* (读写), L0-L2/* (只读)")
    can_operate: list[str] = Field(default_factory=list)
    cannot_do: str = Field(default="修改 L0-L2, 战略决策")
    max_parallel_tasks: int = Field(default=1, ge=1)

    # ===== 任务配置 =====
    task_scales: list[str] = Field(default_factory=lambda: ["S", "M"])
    supported_tasks: list[str] = Field(default_factory=list)

    # ===== 交付标准 =====
    quality_level: str = Field(default="V-2")
    delivery_format: str = Field(default="Markdown")

    # ===== 约束引用 =====
    meta_rules: list[str] = Field(default_factory=lambda: ["Rule-R", "Rule-T", "Rule-I"])
    protocol_t_level: str = Field(default="Tier-2")

    # ===== 扩展字段 =====
    archetype: str | None = Field(default=None)
    reports_to: str | None = Field(default=None)
    capabilities: dict[str, int] | None = Field(default_factory=dict)

    reasoning_interface: str = Field(default="HybridCortex", description="默认推理接口")
    reasoning_config: dict[str, Any] = Field(
        default_factory=lambda: {"mode": "auto", "fallback": "direct_llm", "cortex_version": "v1.0"}
    )

    def to_json(self) -> str:
        """序列化为 JSON"""
        return self.model_dump_json()

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return self.model_dump()


class ClaudeWorkerProfile(BaseWorkerProfile):
    """Claude Worker 专用 Profile"""

    worker_id: str = "claude-code"
    carrier: str | None = "Claude Code"
    trust_score: int = 60
    platform_type: PlatformType = PlatformType.CLI

    capabilities: dict[str, int] | None = Field(
        default_factory=lambda: {
            "implementation": 5,
            "testing": 5,
            "heavy-lifting": 5,
            "ci-cd": 4,
        }
    )

    archetype: str | None = "Heavy Constructor & QA"
    reports_to: str | None = "@CTO"


class KiroWorkerProfile(BaseWorkerProfile):
    """Kiro Worker 专用 Profile"""

    worker_id: str = "kiro-cli"
    carrier: str | None = "Kiro IDE"
    trust_score: int = 60
    platform_type: PlatformType = PlatformType.IDE

    capabilities: dict[str, int] | None = Field(
        default_factory=lambda: {"theoretical": 5, "modeling": 5, "algorithm": 4}
    )

    archetype: str | None = "Theoretical Model Designer"
    reports_to: str | None = "@CTO"


class GeminiWorkerProfile(BaseWorkerProfile):
    """Gemini Worker 专用 Profile"""

    worker_id: str = "gemini-cli"
    carrier: str | None = "Gemini CLI"
    trust_score: int = 60
    platform_type: PlatformType = PlatformType.CLI

    capabilities: dict[str, int] | None = Field(
        default_factory=lambda: {"architecture": 5, "scaffolding": 5, "physical": 5, "interface": 4}
    )

    archetype: str | None = "Architect & Guardian"
    reports_to: str | None = "@CTO"


class OpenCodeWorkerProfile(BaseWorkerProfile):
    """OpenCode Worker 专用 Profile"""

    worker_id: str = "opencode"
    carrier: str | None = "OpenCode"
    trust_score: int = 55
    platform_type: PlatformType = PlatformType.CLI

    capabilities: dict[str, int] | None = Field(
        default_factory=lambda: {
            "documentation": 5,
            "formatting": 5,
            "quick-fix": 4,
            "syntax-sugar": 4,
        }
    )

    archetype: str | None = "Light Cavalry & Scribe"
    reports_to: str | None = "@CTO"


class GenericWorkerProfile(BaseWorkerProfile):
    """通用兜底 Worker Profile"""

    worker_id: str = "generic"
    platform_type: PlatformType = PlatformType.ANY
    trust_score: int = 40

    capabilities: dict[str, int] | None = Field(
        default_factory=lambda: {"generic": 3, "simple-doc": 3, "simple-code": 2}
    )

    archetype: str | None = "Fallback"
    task_scales: list[str] = Field(default_factory=lambda: ["S"])
    max_parallel_tasks: int = 1


# ===== 注册表 =====
WORKER_REGISTRY: dict[str, type[BaseWorkerProfile]] = {
    # CLI Workers
    "claude-code": ClaudeWorkerProfile,
    "kiro-cli": KiroWorkerProfile,
    "gemini-cli": GeminiWorkerProfile,
    "opencode": OpenCodeWorkerProfile,
    "qodercli": GenericWorkerProfile,  # 使用通用 Profile
    # IDE Workers
    "kiro": KiroWorkerProfile,
    "cursor": GenericWorkerProfile,
    "vscode": GenericWorkerProfile,
    "webstorm": GenericWorkerProfile,
    "trae": GenericWorkerProfile,
    "trae-cn": GenericWorkerProfile,
    "openclaw": OpenCodeWorkerProfile,
    # Terminal IDE
    "warp": GenericWorkerProfile,
    # Plugin/Assistant Workers
    "copilot": GenericWorkerProfile,
    "codebuddy": GenericWorkerProfile,
    "iflow": GenericWorkerProfile,
    "crush": GenericWorkerProfile,
    "droid": GenericWorkerProfile,
    "codex": GenericWorkerProfile,
    "kilocode": GenericWorkerProfile,
    # Fallback
    "generic": GenericWorkerProfile,
}


def get_worker_profile(worker_id: str, overrides: dict[str, Any] | None = None) -> BaseWorkerProfile:
    """
    获取 Worker Profile，支持运行时覆盖

    Args:
        worker_id: Worker ID
        overrides: 运行时覆盖配置

    Returns:
        BaseWorkerProfile 实例
    """
    profile_class: type[BaseWorkerProfile] = WORKER_REGISTRY.get(worker_id, GenericWorkerProfile)
    return profile_class.model_validate(overrides or {})


if __name__ == "__main__":
    # 测试基础配置
    base = BaseWorkerProfile(worker_id="test-worker")
    _log.info("基础配置:")
    _log.info(base.to_json())

    # 测试继承配置
    claude = ClaudeWorkerProfile.model_validate({})
    _log.info("\nClaude 配置:")
    _log.info(claude.to_json())

    # 测试运行时覆盖
    override = ClaudeWorkerProfile.model_validate({"trust_score": 70})
    _log.info("\n覆盖配置 (trust_score=70):")
    _log.info(override.to_json())
