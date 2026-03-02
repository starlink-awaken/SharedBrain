import os
import sys
from pathlib import Path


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

    def verify_symlink(self, dst_abs: Path, src_abs: Path) -> bool:
        """验证符号链接是否正确指向源文件"""
        if not dst_abs.is_symlink():
            return False

        try:
            # 获取链接指向的目标
            link_target = dst_abs.resolve()

            # 解析源文件的真实路径
            src_target = src_abs.resolve()

            # 比较是否相同
            return link_target == src_target
        except (OSError, RuntimeError):
            return False

    def create_or_update_link(self, src: str, dst: str) -> bool:
        """创建或更新符号链接，支持自动恢复"""
        src_abs = self.spore_root / src
        dst_abs = self.workspace / dst

        self.stats["total"] += 1

        # 检查源文件是否存在
        if not src_abs.exists():
            print(f"  ⚠️  [Skip] Source missing: {src}", file=sys.stderr)
            self.stats["skipped"] += 1
            return False

        # 确保目标父目录存在
        try:
            os.makedirs(dst_abs.parent, exist_ok=True)
        except OSError as e:
            print(f"  ❌ [Error] Failed to create directory {dst_abs.parent}: {e}", file=sys.stderr)
            self.stats["failed"] += 1
            return False

        # 检查是否需要更新
        if dst_abs.is_symlink():
            if self.verify_symlink(dst_abs, src_abs):
                print(f"  ✓ [Verify] {dst} -> {src}")
                self.stats["verified"] += 1
                return True
            else:
                print(f"  🔄 [Update] Broken link detected: {dst}")
                try:
                    dst_abs.unlink()
                except OSError as e:
                    print(f"  ❌ [Error] Failed to remove broken link {dst}: {e}", file=sys.stderr)
                    self.stats["failed"] += 1
                    return False

        # 创建新链接
        try:
            # 使用相对路径建立链接，增强可移植性
            rel_src = os.path.relpath(src_abs, dst_abs.parent)
            dst_abs.symlink_to(rel_src)

            # 验证链接是否创建成功
            if self.verify_symlink(dst_abs, src_abs):
                print(f"  🔗 [Link] {dst} -> {src}")
                self.stats["created"] += 1
                return True
            else:
                print(f"  ❌ [Error] Link verification failed: {dst}", file=sys.stderr)
                self.stats["failed"] += 1
                return False

        except OSError as e:
            print(f"  ❌ [Error] Failed to create symlink {dst}: {e}", file=sys.stderr)
            self.stats["failed"] += 1
            return False

    def print_summary(self) -> None:
        """打印操作摘要"""
        print("\n" + "="*60)
        print("📊 [LinkManager] 操作摘要")
        print("="*60)
        print(f"  总处理数: {self.stats['total']}")
        print(f"  新建链接: {self.stats['created']}")
        print(f"  更新链接: {self.stats['updated']}")
        print(f"  验证通过: {self.stats['verified']}")
        print(f"  跳过:     {self.stats['skipped']}")
        print(f"  失败:     {self.stats['failed']}")
        print("="*60 + "\n")

        if self.stats["failed"] > 0:
            print(f"⚠️  警告: {self.stats['failed']} 个链接创建失败，请检查错误信息。", file=sys.stderr)


def genesis_reboot():
    """Z-Spore 基因自举：初始化解剖学架构的符号链接映射"""
    # 强制获取项目根目录 (BOS_ROOT)
    # 如果未设置，假设当前工作目录的父目录或当前目录
    bos_root = os.environ.get("BOS_ROOT")
    if not bos_root:
        print("⚠️  警告: BOS_ROOT 环境变量未设置，使用当前工作目录。", file=sys.stderr)
        print("   建议设置: export BOS_ROOT=/path/to/SharedBrain", file=sys.stderr)
    WORKSPACE = Path(bos_root) if bos_root else Path.cwd()

    # 核心路径定义
    SPORE_ROOT = WORKSPACE / "nucleus/Z-Spore"

    print("\n" + "🌀"*40)
    print("🌌 [Z-Spore] 正在启动解剖学架构自举 (Genesis Cycle v5.1)...")
    print(f"🏠 工作目录: {WORKSPACE}")
    print(f"🧬 Spore 根目录: {SPORE_ROOT}")
    print("🌀"*40 + "\n")

    # 验证 SPORE_ROOT 是否存在
    if not SPORE_ROOT.exists():
        print(f"❌ [Error] Spore 根目录不存在: {SPORE_ROOT}", file=sys.stderr)
        print("   请确保 BOS_ROOT 指向正确的 SharedBrain 根目录。", file=sys.stderr)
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
        ("engine/sync_usage_to_eu.py", "organs/D-Economy/organs/sync_usage_to_eu.py")
    ]

    print("🔗 [Step 1] 开始创建/更新符号链接...")

    for src, dst in engines:
        link_manager.create_or_update_link(src, dst)

    link_manager.print_summary()

    if link_manager.stats["failed"] == 0 and link_manager.stats["skipped"] == 0:
        print("✨ [Z-Spore] 全域解剖学神经接驳完成。系统已实现高保真分层。")
        return 0
    else:
        print("⚠️  [Z-Spore] 神经接驳完成，但存在问题，请检查上述警告。", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(genesis_reboot())
