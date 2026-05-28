"""

---

Type: Infrastructure

Status: ACTIVE

Version: 1.0.0

Owner: '@Sage'

Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md

Layer: L3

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
# 🚀 B-OS 引导系统 (Bootstrap System)
# 目的: 实现符号链接的创建、验证和更新，管理系统资产和依赖关系
import logging
import os
import sys
import time
from pathlib import Path

_log = logging.getLogger(__name__)
# 导入指标系统


# 导入指标系统
try:
    from .metrics import counter, get_registry, histogram
except ImportError:
    # 如果metrics.py不存在，创建简单的占位符
    class Counter:
        def __init__(self, *args, **kwargs):
            self._value = 0

        def inc(self, val=1):
            self._value += val

        def get(self) -> int:
            return self._value

    class Histogram:
        def __init__(self, *args, **kwargs):
            self._values = []

        def observe(self, val):
            self._values.append(val)

        def get_stats(self) -> dict:
            if not self._values:
                return {
                    "count": 0,
                    "sum": 0,
                    "avg": 0,
                    "min": 0,
                    "max": 0,
                    "p90": 0,
                    "p95": 0,
                    "p99": 0,
                }
            import statistics

            sorted_vals = sorted(self._values)
            return {
                "count": len(self._values),
                "sum": sum(self._values),
                "avg": statistics.mean(self._values),
                "min": min(self._values),
                "max": max(self._values),
                "p90": sorted_vals[int(len(sorted_vals) * 0.9)] if len(sorted_vals) > 0 else 0,
                "p95": sorted_vals[int(len(sorted_vals) * 0.95)] if len(sorted_vals) > 0 else 0,
                "p99": sorted_vals[int(len(sorted_vals) * 0.99)] if len(sorted_vals) > 0 else 0,
            }

    def counter(*args, **kwargs):
        return Counter(*args, **kwargs)

    def histogram(*args, **kwargs):
        return Histogram(*args, **kwargs)

    def get_registry() -> None:
        return None


class LinkManager:
    """符号链接管理器，提供验证和恢复功能"""

    def __init__(self, workspace: Path, spore_root: Path):
        self.workspace = workspace
        self.spore_root = spore_root
        self.stats = {
            "total": 0,
            "created": 0,
            "updated": 0,
            "verified": 0,
            "failed": 0,
            "skipped": 0,
        }
        self._init_metrics()
        # 验证缓存：{dst_abs_str: (src_abs_str, is_valid, timestamp)}
        self._verification_cache: dict[str, tuple[str, bool, float]] = {}
        self._cache_ttl = 60.0  # 缓存TTL：60秒

    def _init_metrics(self) -> None:
        """初始化指标"""
        self._link_operations = counter(
            "link_manager_operations_total", "Total link operations", {"component": "link_manager"}
        )
        self._link_creates = counter(
            "link_manager_creates_total", "Total links created", {"component": "link_manager"}
        )
        self._link_updates = counter(
            "link_manager_updates_total", "Total links updated", {"component": "link_manager"}
        )
        self._link_verifies = counter(
            "link_manager_verifies_total", "Total link verifications", {"component": "link_manager"}
        )
        self._verifies_from_cache = counter(
            "link_manager_cache_hits_total", "Total cache hits", {"component": "link_manager"}
        )
        self._link_failures = counter(
            "link_manager_failures_total", "Total link failures", {"component": "link_manager"}
        )
        self._link_skips = counter(
            "link_manager_skips_total", "Total links skipped", {"component": "link_manager"}
        )
        self._link_duration = histogram(
            "link_manager_operation_duration_ms",
            "Link operation duration in milliseconds",
            {"component": "link_manager"},
        )
        self._verify_duration = histogram(
            "link_manager_verify_duration_ms",
            "Link verification duration in milliseconds",
            {"component": "link_manager"},
        )

    def verify_symlink(self, dst_abs: Path, src_abs: Path, use_cache: bool = True) -> bool:
        """验证符号链接是否正确指向源文件

        Args:
            dst_abs: 目标符号链接路径
            src_abs: 源文件路径
            use_cache: 是否使用验证缓存（默认True）

        Returns:
            链接是否有效
        """
        start_time = time.perf_counter()
        dst_str = str(dst_abs)
        src_str = str(src_abs)
        current_time = time.time()

        # 检查缓存
        if use_cache:
            cached = self._verification_cache.get(dst_str)
            if cached:
                cached_src, is_valid, timestamp = cached
                # 如果源文件路径相同且缓存未过期
                if cached_src == src_str and (current_time - timestamp) < self._cache_ttl:
                    self._verifies_from_cache.inc()
                    duration = (time.perf_counter() - start_time) * 1000
                    self._verify_duration.observe(duration)
                    return is_valid

        # 实际验证
        self._link_verifies.inc()
        is_valid = self._verify_symlink_impl(dst_abs, src_abs)

        # 更新缓存
        if use_cache:
            self._verification_cache[dst_str] = (src_str, is_valid, current_time)

        duration = (time.perf_counter() - start_time) * 1000
        self._verify_duration.observe(duration)

        return is_valid

    def _verify_symlink_impl(self, dst_abs: Path, src_abs: Path) -> bool:
        """实际的验证实现（不使用缓存）"""
        if not dst_abs.is_symlink():
            return False

        try:
            # 获取链接指向的目标（不跟随链接）
            link_target = os.readlink(dst_abs)

            # 计算期望的相对路径
            expected_target = os.path.relpath(src_abs, dst_abs.parent)

            # 比较链接目标是否正确
            return link_target == expected_target
        except (OSError, RuntimeError):
            return False

    def clear_cache(self) -> None:
        """清除验证缓存"""
        self._verification_cache.clear()
        if hasattr(self, "_verifies_from_cache"):
            self._verifies_from_cache = 0

    def get_cache_stats(self) -> dict:
        """获取缓存统计信息"""
        return {
            "size": len(self._verification_cache),
            "cache_hits": getattr(self, "_verifies_from_cache", 0),
            "ttl_seconds": self._cache_ttl,
        }

    def create_or_update_link(self, src: str, dst: str) -> bool:
        """创建或更新符号链接，支持自动恢复"""
        start_time = time.perf_counter()
        self._link_operations.inc()

        src_abs = self.spore_root / src
        dst_abs = self.workspace / dst

        self.stats["total"] += 1

        # 检查源文件是否存在
        if not src_abs.exists():
            _log.info(f"  ⚠️  [Skip] Source missing: {src}", file=sys.stderr)
            self.stats["skipped"] += 1
            self._link_skips.inc()
            self._link_failures.inc()
            duration = (time.perf_counter() - start_time) * 1000
            self._link_duration.observe(duration)
            return False

        # 确保目标父目录存在
        try:
            os.makedirs(dst_abs.parent, exist_ok=True)
        except OSError as e:
            _log.info(
                f"  ❌ [Error] Failed to create directory {dst_abs.parent}: {e}", file=sys.stderr
            )
            self.stats["failed"] += 1
            self._link_failures.inc()
            duration = (time.perf_counter() - start_time) * 1000
            self._link_duration.observe(duration)
            return False

        # 检查是否需要更新
        try:
            target_exists = dst_abs.exists()
        except OSError as e:
            _log.info(f"  ❌ [Error] Failed to check target {dst}: {e}", file=sys.stderr)
            self.stats["failed"] += 1
            self._link_failures.inc()
            return False

        if target_exists:
            if dst_abs.is_symlink():
                if self.verify_symlink(dst_abs, src_abs):
                    _log.info("  ✓ [Verify] {dst} -> {src}")
                    self.stats["verified"] += 1
                    duration = (time.perf_counter() - start_time) * 1000
                    self._link_duration.observe(duration)
                    return True
                else:
                    _log.info("  🔄 [Update] Broken link detected: {dst}")
                    try:
                        dst_abs.unlink()
                    except OSError as e:
                        _log.info(
                            f"  ❌ [Error] Failed to remove broken link {dst}: {e}", file=sys.stderr
                        )
                        self.stats["failed"] += 1
                        self._link_failures.inc()
                        duration = (time.perf_counter() - start_time) * 1000
                        self._link_duration.observe(duration)
                        return False
            else:
                # 普通文件，需要替换为符号链接
                _log.info("  🔄 [Replace] Regular file detected: {dst}")
                try:
                    dst_abs.unlink()
                except OSError as e:
                    _log.info(
                        f"  ❌ [Error] Failed to remove regular file {dst}: {e}", file=sys.stderr
                    )
                    self.stats["failed"] += 1
                    self._link_failures.inc()
                    duration = (time.perf_counter() - start_time) * 1000
                    self._link_duration.observe(duration)
                    return False

        # 创建新链接
        try:
            # 使用相对路径建立链接，增强可移植性
            rel_src = os.path.relpath(src_abs, dst_abs.parent)
            dst_abs.symlink_to(rel_src)

            # 验证链接是否创建成功
            if self.verify_symlink(dst_abs, src_abs, use_cache=False):
                _log.info("  🔗 [Link] {dst} -> {src}")
                self.stats["created"] += 1
                self._link_creates.inc()
                duration = (time.perf_counter() - start_time) * 1000
                self._link_duration.observe(duration)
                return True
            else:
                _log.info(f"  ❌ [Error] Link verification failed: {dst}", file=sys.stderr)
                self.stats["failed"] += 1
                self._link_failures.inc()
                duration = (time.perf_counter() - start_time) * 1000
                self._link_duration.observe(duration)
                return False

        except OSError as e:
            _log.info(f"  ❌ [Error] Failed to create symlink {dst}: {e}", file=sys.stderr)
            self.stats["failed"] += 1
            self._link_failures.inc()
            duration = (time.perf_counter() - start_time) * 1000
            self._link_duration.observe(duration)
            return False

    def batch_create_or_update_links(self, mappings: list[tuple[str, str]]) -> dict:
        """批量创建或更新符号链接

        Args:
            mappings: [(src, dst), ...] 映射列表

        Returns:
            操作统计信息
        """
        start_time = time.perf_counter()

        results = {
            "total": len(mappings),
            "created": 0,
            "updated": 0,
            "verified": 0,
            "failed": 0,
            "skipped": 0,
            "duration_ms": 0,
        }

        for src, dst in mappings:
            success = self.create_or_update_link(src, dst)
            if success:
                if (
                    self.stats["created"]
                    > results["created"] + results["updated"] + results["verified"]
                ):
                    results["created"] += 1
                elif self.stats["verified"] > results["verified"]:
                    results["verified"] += 1
            else:
                if self.stats["skipped"] > results["skipped"]:
                    results["skipped"] += 1
                else:
                    results["failed"] += 1

        results["duration_ms"] = (time.perf_counter() - start_time) * 1000
        return results

    def print_summary(self) -> None:
        """打印操作摘要"""
        _log.info("\n" + "=" * 60)
        _log.info("📊 [LinkManager] 操作摘要")
        _log.info("=" * 60)
        _log.info("  总处理数: {self.stats['total']}")
        _log.info("  新建链接: {self.stats['created']}")
        _log.info("  更新链接: {self.stats['updated']}")
        _log.info("  验证通过: {self.stats['verified']}")
        _log.info("  跳过:     {self.stats['skipped']}")
        _log.info("  失败:     {self.stats['failed']}")

        # 打印缓存统计
        self.get_cache_stats()
        _log.info("\n📈 [LinkManager] 缓存统计")
        _log.info("-" * 60)
        _log.info("  缓存大小: {cache_stats['size']} 项")
        _log.info("  缓存命中: {cache_stats['cache_hits']} 次")
        _log.info("  缓存TTL: {cache_stats['ttl_seconds']} 秒")

        # 打印性能指标（如果可用）
        if hasattr(self, "_link_duration") and hasattr(self._link_duration, "_values"):
            duration_stats = (
                self._link_duration.get_stats() if hasattr(self._link_duration, "get_stats") else {}
            )
            if duration_stats.get("count", 0) > 0:
                _log.info("\n⚡ [LinkManager] 性能指标")
                _log.info("-" * 60)
                _log.info("  操作总数: {duration_stats['count']}")
                _log.info("  平均耗时: {duration_stats['avg']*1000:.2f} ms")
                _log.info("  最小耗时: {duration_stats['min']*1000:.2f} ms")
                _log.info("  最大耗时: {duration_stats['max']*1000:.2f} ms")
                _log.info("  P95 耗时: {duration_stats.get('p95', 0)*1000:.2f} ms")
                _log.info("  P99 耗时: {duration_stats.get('p99', 0)*1000:.2f} ms")

        _log.info("=" * 60 + "\n")

        if self.stats["failed"] > 0:
            _log.info(
                f"⚠️  警告: {self.stats['failed']} 个链接创建失败，请检查错误信息。", file=sys.stderr
            )


def genesis_reboot() -> int:
    """Z-Spore 基因自举：初始化解剖学架构的符号链接映射"""
    # 强制获取项目根目录 (BOS_ROOT)
    # 如果未设置，假设当前工作目录的父目录或当前目录
    bos_root = os.environ.get("BOS_ROOT")
    if not bos_root:
        _log.info("⚠️  警告: BOS_ROOT 环境变量未设置，使用当前工作目录。", file=sys.stderr)
        _log.info("   建议设置: export BOS_ROOT=/path/to/SharedBrain", file=sys.stderr)
    WORKSPACE = Path(bos_root) if bos_root else Path.cwd()

    # 核心路径定义
    SPORE_ROOT = WORKSPACE / "nucleus/Z-Spore"

    _log.info("\n" + "🌀" * 40)
    _log.info("🌌 [Z-Spore] 正在启动解剖学架构自举 (Genesis Cycle v5.1)...")
    _log.info("🏠 工作目录: {WORKSPACE}")
    _log.info("🧬 Spore 根目录: {SPORE_ROOT}")
    _log.info("🌀" * 40 + "\n")

    # 验证 SPORE_ROOT 是否存在
    if not SPORE_ROOT.exists():
        _log.info(f"❌ [Error] Spore 根目录不存在: {SPORE_ROOT}", file=sys.stderr)
        _log.info("   请确保 BOS_ROOT 指向正确的 SharedBrain 根目录。", file=sys.stderr)
        sys.exit(1)

    # 创建链接管理器
    link_manager = LinkManager(WORKSPACE, SPORE_ROOT)

    # 1. 引擎神经接驳 (SSOT Mapping)
    # 格式: (种子库源路径, 物理执行目标路径)
    engines = [
        # --- 内核层 (Nucleus) ---
        ("init/bootloader.py", "nucleus/Z-Microkernel/organs/bootloader.py"),
        ("engine/env_resolver.py", "nucleus/Z-Microkernel/organs/env_resolver.py"),
        ("engine/llm_adapter.py", "nucleus/Z-Microkernel/organs/llm_adapter.py"),
        ("init/base_membrane.py", "nucleus/Z-Microkernel/organs/base_membrane.py"),
        ("engine/cognitive_bus.py", "nucleus/Z-Microkernel/organs/cognitive_bus.py"),
        ("engine/archetype_distiller.py", "nucleus/Z-Microkernel/organs/archetype_distiller.py"),
        ("engine/membrane_gateway.py", "nucleus/Z-Microkernel/organs/membrane_gateway.py"),
        ("engine/capability_registry.py", "nucleus/Z-Microkernel/organs/capability_registry.py"),
        ("engine/a2a_protocol.py", "nucleus/Z-Microkernel/organs/a2a_protocol.py"),
        ("engine/synapse_hub.py", "nucleus/Z-Microkernel/organs/synapse_hub.py"),
        ("engine/cognitive_gateway.py", "nucleus/Z-Microkernel/organs/cognitive_gateway.py"),
        ("engine/refinement_daemon.py", "nucleus/Z-Microkernel/organs/refinement_daemon.py"),
        ("engine/agent_daemon_base.py", "nucleus/Z-Microkernel/organs/agent_daemon_base.py"),
        ("engine/claude_worker.py", "nucleus/Z-Microkernel/organs/claude_worker.py"),
        ("engine/kiro_adapter.py", "nucleus/Z-Microkernel/organs/kiro_adapter.py"),
        ("engine/opencode_worker.py", "nucleus/Z-Microkernel/organs/opencode_worker.py"),
        ("engine/gemini_worker.py", "nucleus/Z-Microkernel/organs/gemini_worker.py"),
        ("engine/copilot_worker.py", "nucleus/Z-Microkernel/organs/copilot_worker.py"),
        ("engine/leviathan_dashboard.py", "nucleus/Z-Microkernel/organs/leviathan_dashboard.py"),
        ("engine/compute_harvester.py", "nucleus/Z-Microkernel/organs/compute_harvester.py"),
        # --- 器官层 (Organs) ---
        ("engine/primordial_toolkit.py", "organs/D-Genesis/organs/primordial_toolkit.py"),
        ("engine/resource_telemetry.py", "organs/D-Immunity/organs/resource_telemetry.py"),
        ("engine/sync_usage_to_eu.py", "organs/D-Economy/organs/sync_usage_to_eu.py"),
    ]

    _log.info("🔗 [Step 1] 开始创建/更新符号链接...")

    for src, dst in engines:
        link_manager.create_or_update_link(src, dst)

    link_manager.print_summary()

    if link_manager.stats["failed"] == 0 and link_manager.stats["skipped"] == 0:
        _log.info("✨ [Z-Spore] 全域解剖学神经接驳完成。系统已实现高保真分层。")
        return 0
    else:
        _log.info("⚠️  [Z-Spore] 神经接驳完成，但存在问题，请检查上述警告。", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(genesis_reboot())
