from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import logging
import os

from organs.D_Execution.organs.intent_digestor import Digestor

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

"""
---
Type: Engine
Status: ACTIVE
Version: 1.1.0
Owner: '@Gemini-CLI'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-05_phagocytosis_protocol.md
Layer: L3
Constraint: "[!!] PHAGOCYTOSIS_LOOP_ACTIVE"
---
"""
# 🦠 吞噬者核心 (The Phagocyte Core - PC-01)
# 职责: 自动化驱动 [扫描 -> 提取 -> 重构 -> 归档] 的大动脉循环。

_log = logging.getLogger(__name__)
BOS_ROOT = os.environ.get("BOS_ROOT", ".")


class PhagocyteCore(BaseMembrane):
    """吞噬者核心 - 驱动系统的自动演化与遗留资产消化"""

    def __init__(self) -> None:
        super().__init__()
        try:
            EnergyLedger = __import__(
                "organs.D_Economy.organs.energy_ledger", fromlist=["EnergyLedger"]
            ).EnergyLedger  # noqa: PLC0415 – lazy cross-domain
        except (ImportError, AttributeError):
            EnergyLedger = None
        try:
            RefactoringEngine = __import__(
                "organs.D_Genesis.organs.refactoring_engine", fromlist=["RefactoringEngine"]
            ).RefactoringEngine  # noqa: PLC0415 – lazy cross-domain
        except (ImportError, AttributeError):
            RefactoringEngine = None
        try:
            # syntax_auditor uses BOS_ROOT to locate base_membrane.py at module load
            # time; temporarily pin to real project root so the import works even in
            # test environments that redirect BOS_ROOT to a temporary directory.
            import sys as _sys

            if "organs.D_Immunity.organs.syntax_auditor" in _sys.modules:
                try:
                    Auditor = __import__(
                        "organs.D_Immunity.organs.syntax_auditor", fromlist=["Auditor"]
                    ).Auditor  # noqa: PLC0415
                except (ImportError, AttributeError):
                    Auditor = None
            else:
                from nucleus.Z_Microkernel.organs.paths import ProjectPaths

                _real_root = str(ProjectPaths.ROOT)
                _orig = os.environ.get("BOS_ROOT")
                os.environ["BOS_ROOT"] = _real_root
                try:
                    try:
                        Auditor = __import__(
                            "organs.D_Immunity.organs.syntax_auditor", fromlist=["Auditor"]
                        ).Auditor  # noqa: PLC0415
                    except (ImportError, AttributeError):
                        Auditor = None
                finally:
                    if _orig is not None:
                        os.environ["BOS_ROOT"] = _orig
                    else:
                        os.environ.pop("BOS_ROOT", None)
            _auditor = Auditor
        except (
            OSError,
            RuntimeError,
            TypeError,
            ValueError,
        ):  # graceful degradation if unavailable
            _auditor = None
        self.ledger = EnergyLedger() if EnergyLedger else None
        self.digestor = Digestor
        self._refactor_engine = RefactoringEngine() if RefactoringEngine else None
        self._auditor = _auditor

    def scan_trash(self, trash_dir: str = "support/trash") -> None:
        """扫描 legacy 目录并自动创建吞噬意图粒子。

        Args:
            trash_dir: 待扫描的遗留资产目录路径。
        """
        _log.info("🦠 [Phagocyte] 开始扫描待吞噬目录: {trash_dir}")

        if not os.path.exists(trash_dir):
            _log.info("⚠️ [Phagocyte] 目录不存在: {trash_dir}")
            return

        files = [f for f in os.listdir(trash_dir) if f.endswith(".py") or f.endswith(".md")]

        for f in files:
            file_path = os.path.join(trash_dir, f)
            _log.info("  🍴 发现待消化资产: {f}")

            if self.digestor:
                intent = f"吞噬并重构遗留资产: {file_path}"
                root = self.digestor.ingest(intent)
                self.digestor.digest(root)
                _log.info("  ✅ [Phagocyte] 已为 {f} 创建代谢粒子 {root.id}")
            else:
                _log.info("  ⚠️ [Phagocyte] Digestor 不可用，跳过 {f}")

    def synthesize(self, file_path: str, metadata: dict) -> bool:
        """执行物理合成：重构并审计。

        Args:
            file_path: 目标文件路径。
            metadata: 重构所需的元数据。

        Returns:
            合成与审计是否成功。
        """
        _log.info("🧬 [Phagocyte] 正在合成目标: {file_path}")

        if not self._refactor_engine or not self._auditor:
            _log.info("⚠️ [Phagocyte] 重构引擎或审计器不可用")
            return False

        try:
            with open(file_path, encoding="utf-8") as f:
                legacy_code = f.read()

            # 1. 应用重构模板
            refactored_code = self._refactor_engine.apply_template(
                "l3_organ", legacy_code, metadata
            )

            # 2. 免疫审计
            result = self._auditor.audit(payload=refactored_code)
            if not result.is_valid:
                _log.info("🛡️ [Phagocyte] 免疫审计失败: {result.error_msg}")
                return False

            # 3. 物理落盘 (模拟，真实落盘应由 Executor 处理)
            _log.info("✅ [Phagocyte] 合成成功并已通过免疫审计: {file_path}")
            return True
        except (OSError, TypeError, ValueError, AttributeError) as e:
            _log.info("⚠️ [Phagocyte] 合成异常: %s", e)
            return False

    def digest_target(self, file_path: str) -> str | None:
        """执行单体逻辑吞噬循环。

        Args:
            file_path: 目标文件路径。

        Returns:
            根意图粒子的 ID，若失败则返回 None。
        """
        _log.info("\n🦠 [Phagocyte] 启动对 {file_path} 的吞噬循环...")

        if self.digestor:
            intent = f"吞噬并重构单一目标: {file_path}"
            root = self.digestor.ingest(intent)
            self.digestor.digest(root)

            _log.info("  ✅ [Phagocyte] 已为 {file_path} 孵化 {len(sub_particles)} 个代谢粒子")
            return root.id
        else:
            _log.info("  ⚠️ [Phagocyte] Digestor 不可用，无法消化 {file_path}")
            return None

    def validate_internal_state(self) -> bool:
        """验证吞噬者内部状态。

        Returns:
            如果能量账本已初始化则返回 True。
        """
        return self.ledger is not None


if __name__ == "__main__":
    pc = PhagocyteCore()
    # 执行实战验证
    pc.digest_target("support/trash/ancient_assets/economy_simulation_rfc015.py")
