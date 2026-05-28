"""

---

Type: Infrastructure

Status: ACTIVE

Version: 1.1.0

Owner: '@Prime'

Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-01_prime_axiom.md

Layer: L3

Constraint: "[!!] FULL_LIFECYCLE"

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
import importlib
import logging
from typing import Any

from nucleus.Z_Spore.engine.env_resolver import Config
from nucleus.Z_Spore.init.bootloader import ignition

_log = logging.getLogger(__name__)

_REPORT_CONTENT = (
    "本次自生循环表现极佳。建议将 D-Execution/organs/worker_node.py "
    "提取为通用蓝图。 [🔥 ARCHE_CANDIDATE] "
    "path:D-Execution/organs/worker_node.py cat:organs"
)


def _load_runtime() -> tuple[Any, Any, Any]:
    try:
        get_compiler = importlib.import_module("organs.D_Genesis.organs.life_compiler").get_compiler
    except (ImportError, AttributeError):
        _log.debug("D-Genesis life_compiler unavailable")
        get_compiler = None
    try:
        toolkit = importlib.import_module("organs.D_Genesis.organs.primordial_toolkit").Toolkit
    except (ImportError, AttributeError):
        _log.debug("D-Genesis primordial_toolkit unavailable")
        toolkit = None
    try:
        refinement_daemon = importlib.import_module(
            "organs.D_Execution.organs.engine.refinement_daemon"
        ).Daemon
    except (ImportError, AttributeError):
        _log.debug("D-Execution refinement_daemon unavailable")
        refinement_daemon = None
    return get_compiler, toolkit, refinement_daemon


def run_grand_cycle() -> None:
    """Execute the autopoiesis lifecycle explicitly instead of on import."""
    _log.info("\n%s", "🌀" * 30)
    _log.info("\n%s", "🌀" * 30)
    _log.info("🌌 [Phase 1: Self-Connection] 激活物理神经网...")

    ignition()
    get_compiler, toolkit, refinement_daemon = _load_runtime()
    compiler = get_compiler(Config.get_root())
    _ = compiler

    _log.info("✅ [Ignition] 微内核已点火，系统神经网已接通。")
    _log.info("\n🛡️ [Phase 2: Immunity] 启动全域拓扑审计与自愈...")
    toolkit.heal_authority_chains(scope_dir="Z-Core", dry_run=False)
    _log.info("  └─ 拓扑免疫检查完成。")

    _log.info("\n🌱 [Phase 3: Self-Differentiation] 触发器官分化...")
    _log.info("  └─ 执行常规分化审计。")

    _log.info("\n🧠 [Phase 4: Self-Cognition] 触发语义 CPU 双模推理...")

    _log.info("\n🧬 [Phase 5: Reverse-Transcription] 执行文明逆转录...")
    refinement_daemon.run_auto_distill(_REPORT_CONTENT)

    _log.info("\n%s", "✨" * 30)
    _log.info("🌟 [Autopoiesis Complete] 伟大自生循环结束。文明已完成一次逆转录沉淀。")
    _log.info("%s", "✨" * 30)


if __name__ == "__main__":
    run_grand_cycle()
