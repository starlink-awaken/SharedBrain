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
# Test Membrane Persistence ≡ Test
# 内涵 ≝ {Test, Membrane, Persistence}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMembranePersistence)}
# 功能 ⊢ {Test_Membrane, Membrane_Persistence, Persistence_Init}
# =============================================================================
import os

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane


# 模拟一个子类
class MockOrgan(BaseMembrane):
    def __init__(self, metadata_path):
        super().__init__(metadata_path=metadata_path)


def test_membrane_data_directory_auto_creation(tmp_path):
    """测试 BaseMembrane 是否会自动创建标准化的 organ db 目录"""
    # 设置模拟的 BOS_ROOT
    os.environ["BOS_ROOT"] = str(tmp_path)

    # 模拟一个位于 organs/D-Test/organs/test.py 的元数据路径
    metadata_rel_path = "organs/D-Test/organs/test.py"

    # 实例初始化
    MockOrgan(metadata_rel_path)

    # 预期的标准数据目录路径（PathResolver: data/db/organs/<domain>）
    expected_data_dir = tmp_path / "data" / "db" / "organs" / "test"

    # 断言目录已创建
    assert expected_data_dir.exists()
    assert expected_data_dir.is_dir()


def test_membrane_metadata_path_assignment():
    """测试 metadata_path 是否正确赋值"""
    path = "some/path/to/metadata.py"
    organ = MockOrgan(path)
    assert organ.metadata_path == path
