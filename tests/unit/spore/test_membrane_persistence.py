import os
import sys
import pytest
from pathlib import Path

# --- B-OS 神经接驳 ---
BOS_ROOT = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(BOS_ROOT / "nucleus" / "Z-Spore" / "init"))

from base_membrane import BaseMembrane

# 模拟一个子类
class MockOrgan(BaseMembrane):
    def __init__(self, metadata_path):
        super().__init__(metadata_path=metadata_path)

def test_membrane_data_directory_auto_creation(tmp_path):
    """测试 BaseMembrane 是否会自动创建 data/ 目录"""
    # 设置模拟的 BOS_ROOT
    os.environ["BOS_ROOT"] = str(tmp_path)
    
    # 模拟一个位于 organs/D-Test/organs/test.py 的元数据路径
    metadata_rel_path = "organs/D-Test/organs/test.py"
    
    # 实例初始化
    organ = MockOrgan(metadata_rel_path)
    
    # 预期的 data 目录路径
    expected_data_dir = tmp_path / "organs" / "D-Test" / "data"
    
    # 断言目录已创建
    assert expected_data_dir.exists()
    assert expected_data_dir.is_dir()

def test_membrane_metadata_path_assignment():
    """测试 metadata_path 是否正确赋值"""
    path = "some/path/to/metadata.py"
    organ = MockOrgan(path)
    assert organ.metadata_path == path
