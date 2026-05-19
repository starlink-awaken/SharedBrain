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
# Test Architecture Simple ≡ Test
# 内涵 ≝ {Test, Architecture, Simple}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestArchitectureSimple)}
# 功能 ⊢ {Test_Architecture, Architecture_Simple, Simple_Init}
# =============================================================================

"""
架构合规性测试套件 (简化版)

测试范围:
- 分形架构合规性
- 细胞膜协议验证
- 禁止模式检查

目标：确保架构约束不被违反
"""

from pathlib import Path

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

# ── 辅助函数 ─────────────────────────────────────────────────


def get_project_root():
    """获取项目根目录"""
    return Path(__file__).parent.parent.parent


# ════════════════════════════════════════════════════════════════
# 分形架构合规性测试
# ════════════════════════════════════════════════════════════════


class TestFractalArchitecture:
    """分形架构测试"""

    def test_soul_exists(self):
        """docs/archive/root_cleanup_20260428/SOUL.md 必须存在"""
        soul_file = get_project_root() / "docs/archive/root_cleanup_20260428/SOUL.md"
        assert soul_file.exists(), "docs/archive/root_cleanup_20260428/SOUL.md 必须存在"

    def test_readme_exists(self):
        """README.md 必须存在"""
        readme_file = get_project_root() / "README.md"
        assert readme_file.exists(), "README.md 必须存在"

    def test_organs_directory_structure(self):
        """Organs 目录结构正确"""
        organs_dir = get_project_root() / "organs"
        assert organs_dir.exists(), "organs/ 目录必须存在"

        # 检查主要 Domain 是否存在
        expected_domains = ["D-Execution", "D-Economy", "D-Immunity", "D-Memory"]
        for domain in expected_domains:
            domain_path = organs_dir / domain
            assert domain_path.exists(), f"{domain} 目录必须存在"

    def test_nucleus_directory_structure(self):
        """Nucleus 目录结构正确"""
        nucleus_dir = get_project_root() / "nucleus"
        assert nucleus_dir.exists(), "nucleus/ 目录必须存在"

        # 检查 Z-Spore 和 Z-Core 是否存在
        assert (nucleus_dir / "Z-Spore").exists(), "Z-Spore 目录必须存在"
        assert (nucleus_dir / "Z-Core").exists(), "Z-Core 目录必须存在"


# ════════════════════════════════════════════════════════════════
# 细胞膜协议测试
# ════════════════════════════════════════════════════════════════


class TestMembraneProtocol:
    """细胞膜协议测试"""

    def test_base_membrane_exists(self):
        """BaseMembrane 必须存在"""
        base_membrane = get_project_root() / "nucleus/Z-Microkernel/organs/base_membrane.py"
        assert base_membrane.exists(), "BaseMembrane 必须存在"

    def test_execution_coordinator_inherits_membrane(self):
        """ExecutionCoordinator 应继承 BaseMembrane"""
        from organs.D_Execution.organs.execution_coordinator import ExecutionCoordinator

        assert issubclass(ExecutionCoordinator, BaseMembrane), (
            "ExecutionCoordinator 应通过 public shim 导出 BaseMembrane 实现"
        )

    def test_energy_ledger_inherits_membrane(self):
        """EnergyLedger 应继承 BaseMembrane"""
        organ_file = get_project_root() / "organs/D-Economy/organs/energy_ledger.py"
        if organ_file.exists():
            content = organ_file.read_text(encoding="utf-8")
            assert "BaseMembrane" in content, "EnergyLedger 应继承 BaseMembrane"


# ════════════════════════════════════════════════════════════════
# 禁止模式测试
# ════════════════════════════════════════════════════════════════


class TestForbiddenPatterns:
    """禁止模式测试"""

    def test_no_eval_in_core_organs(self):
        """核心器官禁止使用 eval()"""
        core_organs = [
            "organs/D-Execution/organs/execution_coordinator.py",
            "organs/D-Economy/organs/energy_ledger.py",
        ]

        root = get_project_root()
        for organ_path in core_organs:
            full_path = root / organ_path
            if full_path.exists():
                content = full_path.read_text(encoding="utf-8")
                assert "eval(" not in content, f"{organ_path} 禁止使用 eval()"

    def test_no_exec_in_core_organs(self):
        """核心器官禁止使用 exec()"""
        core_organs = [
            "organs/D-Execution/organs/execution_coordinator.py",
            "organs/D-Economy/organs/energy_ledger.py",
        ]

        root = get_project_root()
        for organ_path in core_organs:
            full_path = root / organ_path
            if full_path.exists():
                content = full_path.read_text(encoding="utf-8")
                assert "exec(" not in content, f"{organ_path} 禁止使用 exec()"


# ════════════════════════════════════════════════════════════════
# 测试覆盖率检查
# ════════════════════════════════════════════════════════════════


class TestTestCoverage:
    """测试覆盖率检查"""

    def test_tests_directory_exists(self):
        """tests/ 目录必须存在"""
        tests_dir = get_project_root() / "tests"
        assert tests_dir.exists(), "tests/ 目录必须存在"

    def test_unit_tests_exist(self):
        """单元测试必须存在"""
        unit_dir = get_project_root() / "tests/unit"
        assert unit_dir.exists(), "tests/unit/ 目录必须存在"

        # 检查是否有测试文件
        test_files = list(unit_dir.rglob("test_*.py"))
        assert len(test_files) > 0, "应有单元测试文件"

    def test_d_execution_tests_exist(self):
        """D-Execution 测试必须存在"""
        test_dir = get_project_root() / "tests/unit/D-Execution"
        assert test_dir.exists(), "tests/unit/D-Execution/ 目录必须存在"

        test_files = list(test_dir.glob("test_*.py"))
        assert len(test_files) > 0, "应有 D-Execution 测试文件"


# ════════════════════════════════════════════════════════════════
# 架构统计测试
# ════════════════════════════════════════════════════════════════


class TestArchitectureStatistics:
    """架构统计测试"""

    def test_domain_count(self):
        """Domain 数量正确"""
        organs_dir = get_project_root() / "organs"
        domains = [d for d in organs_dir.iterdir() if d.is_dir() and d.name.startswith("D-")]
        assert len(domains) >= 4, f"应有至少 4 个 Domain，当前有 {len(domains)} 个"

    def test_test_file_count(self):
        """测试文件数量统计"""
        tests_dir = get_project_root() / "tests"
        test_files = list(tests_dir.rglob("test_*.py"))

        # 应有至少 20 个测试文件
        assert len(test_files) >= 20, f"应有至少 20 个测试文件，当前有 {len(test_files)} 个"
