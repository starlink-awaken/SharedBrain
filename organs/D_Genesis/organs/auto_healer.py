"""
---
Type: Organ
Status: ACTIVE
Version: 1.4.0
Owner: '@Architect'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Constraint: "[!!] AUTO_HEALER_FEDERATED_BROADCAST"
Summary: '自动化自愈闭环 (AutoHealer v2.2)：集成程序性记忆提炼。'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Auto Healer ≡ Module
# 内涵 ≝ {Auto, Healer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AutoHealer)}
# 功能 ⊢ {Auto_Healer, Init_Auto, Validate_Healer}
# =============================================================================


import asyncio
import importlib
import logging
import os
import sqlite3
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from organs.D_Genesis.organs.refactoring_engine import RefactoringEngine

_log = logging.getLogger(__name__)

_LEDGER_OPERATIONAL_ERRORS = (
    AttributeError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
    sqlite3.Error,
)
_FEDERATION_OPERATIONAL_ERRORS = (
    AttributeError,
    ImportError,
    ModuleNotFoundError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
)
_IMPACT_SCOPE_READ_ERRORS = (OSError, UnicodeDecodeError)
_IMPACT_SCOPE_DISCOVERY_ERRORS = (OSError,)
_AUTO_HEALER_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "builtins",
    "sqlite3",
)


def _is_supported_auto_healer_error(exc: BaseException) -> bool:
    """Allow only builtin/sqlite operational failures to degrade gracefully."""

    exc_module = type(exc).__module__
    return any(
        exc_module == prefix or exc_module.startswith(f"{prefix}.")
        for prefix in _AUTO_HEALER_SUPPORTED_ERROR_MODULE_PREFIXES
    )


def _load_fact_graph() -> object | None:
    try:
        fact_graph_module = importlib.import_module("organs.D_Memory.organs.fact_graph")
    except (ImportError, ModuleNotFoundError, AttributeError, OSError) as exc:
        if not _is_supported_auto_healer_error(exc):
            raise
        _log.debug("⚠️ [AutoHealer] FactGraph unavailable: %s", exc)
        return None

    graph_getter = getattr(fact_graph_module, "get_graph", None) or getattr(
        fact_graph_module, "get_fact_graph", None
    )
    if callable(graph_getter):
        try:
            return graph_getter()
        except (OSError, RuntimeError, TypeError, ValueError, sqlite3.Error) as exc:
            if not _is_supported_auto_healer_error(exc):
                raise
            _log.debug("⚠️ [AutoHealer] FactGraph unavailable: %s", exc)
            return None

    graph = getattr(fact_graph_module, "Graph", None)
    if graph is None:
        _log.debug("⚠️ [AutoHealer] FactGraph proxy unavailable")
        return None
    return graph


@dataclass
class HealingMetrics:
    """自愈过程的代谢指标"""

    eu_cost: float = 0.0
    tests_run: int = 0
    tests_passed: int = 0
    tests_failed: int = 0
    healing_duration_ms: float = 0.0
    impact_files: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "eu_cost": self.eu_cost,
            "tests_run": self.tests_run,
            "tests_passed": self.tests_passed,
            "tests_failed": self.tests_failed,
            "healing_duration_ms": self.healing_duration_ms,
            "impact_files": self.impact_files,
            "success_rate": self.tests_passed / max(self.tests_run, 1),
        }


@dataclass
class HealingResult:
    """自愈操作结果"""

    status: str  # success, failed, partial
    action_taken: str
    metrics: HealingMetrics
    error_message: str | None = None
    patch_diff: str | None = None

    def to_dict(self) -> dict[str, Any]:
        result = {
            "status": self.status,
            "action_taken": self.action_taken,
            "metrics": self.metrics.to_dict(),
        }
        if self.error_message:
            result["error"] = self.error_message
        if self.patch_diff:
            result["patch_diff"] = self.patch_diff
        return result


class AutoHealer:
    """自动化自愈管道 — 生产级版本 v2.2 (Procedural Memory)"""

    def __init__(
        self, energy_ledger: object | None = None, metabolic_monitor: object | None = None
    ) -> None:
        self.refactor_engine = RefactoringEngine()
        self.energy_ledger = energy_ledger
        self.metabolic_monitor = metabolic_monitor
        self._healing_threshold = 0.8  # 80% 成功率阈值

    async def heal(
        self,
        failure_pattern: str,
        target_file: str,
        proposed_code: str | None = None,
        agent_id: str | None = "auto_healer",
    ) -> dict[str, Any]:
        """
        触发基于故障模式的自动修复流程（v2.2 联邦增强版）。
        """
        import time

        start_time = time.time()

        _log.info(f"🩺 [AutoHealer v2.2] Initiating healing process for: {failure_pattern}")
        metrics = HealingMetrics()

        try:
            with open(target_file) as f:
                source_code = f.read()
        except FileNotFoundError:
            return HealingResult(
                status="error",
                action_taken="none",
                metrics=metrics,
                error_message=f"File {target_file} not found",
            ).to_dict()

        impact_files = self._analyze_impact_scope(target_file)
        metrics.impact_files = impact_files
        related_tests = self._identify_related_tests(target_file)

        if proposed_code is None:
            return HealingResult(
                status="error",
                action_taken="none",
                metrics=metrics,
                error_message="Auto-healing requires external code generation.",
            ).to_dict()

        success, report = self._run_sandbox_validation(
            target_file, proposed_code, related_tests, metrics
        )

        duration_ms = (time.time() - start_time) * 1000
        metrics.healing_duration_ms = duration_ms
        metrics.eu_cost = self._estimate_healing_cost(metrics)

        if self.energy_ledger and agent_id:
            try:
                self.energy_ledger.deduct_eu(
                    agent_id=agent_id, operation="AUTO_HEALING", ref_id=f"heal_{target_file}"
                )
            except _LEDGER_OPERATIONAL_ERRORS as e:
                if not _is_supported_auto_healer_error(e):
                    raise
                _log.warning(f"⚠️ [AutoHealer] EU deduction failed: {e}")

        if success:
            _log.info("✅ [AutoHealer] Healing successful!")
            patch_diff = self._generate_diff(source_code, proposed_code)

            # [RFC-024] 联邦广播修复事实
            await self._broadcast_healing_fact(failure_pattern, patch_diff, metrics)

            # [RFC-029] 程序性记忆提炼
            self._distill_procedural_memory(failure_pattern, target_file, patch_diff)

            return HealingResult(
                status="success",
                action_taken="patch_applied",
                metrics=metrics,
                patch_diff=patch_diff,
            ).to_dict()
        else:
            _log.warning(f"❌ [AutoHealer] Healing failed: {report}")
            return HealingResult(
                status="failed", action_taken="none", metrics=metrics, error_message=report
            ).to_dict()

    def _distill_procedural_memory(self, pattern: str, target: str, patch: str) -> bool:
        """[RFC-029] 将成功修复的经验提炼为程序性记忆。"""
        graph = _load_fact_graph()
        if graph is None:
            return False

        try:
            fact_id = graph.add_fact(
                sub=f"failure:{pattern[:30]}",
                pred="resolved_by",
                obj=f"patch:{target}",
                metadata={
                    "type": "procedural",
                    "full_pattern": pattern,
                    "target_file": target,
                    "patch_diff": patch,
                    "importance": 0.9,
                },
            )
            _log.info(f"🧠 [AutoHealer] Distilled procedural memory: {fact_id}")
            return True
        except (AttributeError, TypeError, ValueError, OSError, RuntimeError, sqlite3.Error) as e:
            _log.debug(f"⚠️ [AutoHealer] Procedural distillation failed: {e}")
            return False

    async def _broadcast_healing_fact(
        self, pattern: str, diff: str, metrics: HealingMetrics
    ) -> None:
        """将成功的修复结果作为 Fact 广播至联邦网络。"""
        try:
            from nucleus.Z_Microkernel.organs.uri_router import Router

            # ── Step 1: Propose to federated healing coordinator ──────────
            healing_proposal = {
                "node_id": os.environ.get("BOS_NODE_ID", "local-healer"),
                "failure_pattern": pattern,
                "patch_diff": diff,
                "validation_result": {"success_rate": metrics.to_dict()["success_rate"]},
            }
            try:
                proposal_res = await asyncio.wait_for(
                    Router.call("bos://gateway/healing/propose", healing_proposal),
                    timeout=5.0,
                )
                _log.info(
                    "🏥 [AutoHealer] Proposed healing to federation: %s",
                    proposal_res.get("patch_id", "unknown"),
                )
            except _FEDERATION_OPERATIONAL_ERRORS as e:
                if not _is_supported_auto_healer_error(e):
                    raise
                _log.debug("⚠️ [AutoHealer] Federation healing proposal failed: %s", e)

            # ── Step 2: Broadcast fact via P2P ────────────────────────────
            fact = {
                "sub": f"pattern:{pattern[:30]}",
                "pred": "healed_by",
                "obj": "patch",
                "metadata": {
                    "failure_pattern": pattern,
                    "patch_diff": diff,
                    "success_rate": metrics.to_dict()["success_rate"],
                    "source_node": os.environ.get("BOS_NODE_ID", "local-healer"),
                },
            }

            # 调用 D-Gateway 发起广播
            res = await asyncio.wait_for(
                Router.call("bos://gateway/p2p/broadcast", {"facts": [fact]}),
                timeout=5.0,
            )
            if res.get("status") == "success":
                _log.info("📡 [AutoHealer] Successfully broadcasted immunity fact to federation.")
            else:
                _log.debug(f"⚠️ [AutoHealer] Broadcast failed: {res.get('message')}")
        except _FEDERATION_OPERATIONAL_ERRORS as e:
            if not _is_supported_auto_healer_error(e):
                raise
            _log.debug(f"⚠️ [AutoHealer] Failed to broadcast healing fact: {e}")

    def _identify_related_tests(self, file_path: str) -> list[str]:
        if not self._is_repo_managed_file(file_path):
            return []

        related = []
        base_name = os.path.basename(file_path)
        module_name = base_name.replace(".py", "")
        project_root = self._get_repo_root()
        search_dir = os.path.join(project_root, "tests")
        test_file_name = f"test_{base_name}"
        alt_test_file_name = f"test_{base_name.replace('-', '_')}"
        try:
            cmd = [
                "grep",
                "-rlE",
                f"import .*{module_name}|from .*{module_name} import",
                search_dir,
            ]
            output = subprocess.check_output(cmd, text=True).splitlines()
            related.extend(
                [f for f in output if f.endswith(".py") and os.path.basename(f).startswith("test_")]
            )
        except subprocess.CalledProcessError:
            pass
        for root, _, files in os.walk(search_dir):
            if test_file_name in files:
                related.append(os.path.join(root, test_file_name))
            elif alt_test_file_name in files:
                related.append(os.path.join(root, alt_test_file_name))
        return list(set(related))

    def _run_sandbox_validation(
        self,
        file_path: str,
        proposed_code: str,
        related_tests: list[str] | None = None,
        metrics: HealingMetrics | None = None,
    ) -> tuple[bool, str]:
        with tempfile.TemporaryDirectory() as sandbox:
            file_name = os.path.basename(file_path)
            sandbox_src = os.path.join(sandbox, file_name)
            with open(sandbox_src, "w") as f:
                f.write(proposed_code)
            res = subprocess.run(
                [sys.executable, "-m", "py_compile", sandbox_src], capture_output=True, text=True
            )
            if res.returncode != 0:
                return False, f"Syntax error: {res.stderr}"
            if related_tests:
                env = os.environ.copy()
                project_root = self._get_repo_root()
                env["PYTHONPATH"] = f"{sandbox}:{project_root}:{env.get('PYTHONPATH', '')}"
                passed, failed = 0, 0
                for t in related_tests:
                    test_res = subprocess.run(
                        [sys.executable, "-m", "pytest", t, "-v", "--tb=short"],
                        capture_output=True,
                        text=True,
                        env=env,
                    )
                    if test_res.returncode not in (0, 5):
                        failed += 1
                    else:
                        passed += 1
                if metrics:
                    metrics.tests_run = passed + failed
                    metrics.tests_passed = passed
                    metrics.tests_failed = failed
                return failed == 0, f"Tests: {passed} passed, {failed} failed."
            return True, "Syntax check passed."

    def _analyze_impact_scope(self, target_file: str) -> list[str]:
        if not self._is_repo_managed_file(target_file):
            return []

        impact_files = []
        try:
            base_name = os.path.basename(target_file)
            module_name = base_name.replace(".py", "")
            project_root = self._get_repo_root()
            for root, _, files in os.walk(project_root):
                if any(skip in root for skip in ["tests/", "__pycache__/", ".venv/"]):
                    continue
                for file in files:
                    if file.endswith(".py") and file != base_name:
                        file_path = os.path.join(root, file)
                        try:
                            with open(file_path, encoding="utf-8") as f:
                                if f"import {module_name}" in f.read():
                                    impact_files.append(file_path)
                        except _IMPACT_SCOPE_READ_ERRORS as exc:
                            if not _is_supported_auto_healer_error(exc):
                                raise
                            _log.debug(
                                "⚠️ [AutoHealer] Skipping impact scan for %s: %s",
                                file_path,
                                exc,
                            )
        except _IMPACT_SCOPE_DISCOVERY_ERRORS as exc:
            if not _is_supported_auto_healer_error(exc):
                raise
            _log.debug(
                "⚠️ [AutoHealer] Impact scope analysis failed for %s: %s",
                target_file,
                exc,
            )
        return list(set(impact_files))

    def _estimate_healing_cost(self, metrics: HealingMetrics) -> float:
        return round(1.0 + metrics.tests_run * 0.1 + metrics.tests_failed * 0.5, 2)

    def _generate_diff(self, original: str, modified: str) -> str:
        import difflib

        diff = difflib.unified_diff(
            original.splitlines(True),
            modified.splitlines(True),
            fromfile="original",
            tofile="modified",
            lineterm="",
        )
        return "".join(diff)

    def _get_repo_root(self) -> str:
        module_dir = Path(__file__).resolve().parent
        search_starts = [module_dir, Path(os.getcwd()).resolve()]
        for start in search_starts:
            for candidate in (start, *start.parents):
                if (candidate / ".git").exists():
                    return str(candidate)
        return str(Path(os.getcwd()).resolve())

    def _is_repo_managed_file(self, file_path: str) -> bool:
        try:
            repo_root = Path(self._get_repo_root()).resolve()
            target_path = Path(file_path)
            if target_path.is_absolute():
                target = target_path.resolve()
            else:
                target = (repo_root / target_path).resolve()
            return target.is_relative_to(repo_root)
        except (OSError, RuntimeError, ValueError):
            return False
