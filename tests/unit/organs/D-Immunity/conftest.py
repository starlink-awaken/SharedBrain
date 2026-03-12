"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Immunity/tests/conftest.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity_Organ ≡ Security_System
# 内涵 ≝ {Scan, Detect, Heal, Protect}
# 外延 ≝ {i | i ∈ D-Immunity ∧ protects(i, System)}
# 功能 ⊢ {ScanThreats, DetectViolations, HealSystem}
# =============================================================================

"""
D-Immunity Domain 测试配置
"""

import os
import sys
import tempfile

import pytest

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))



@pytest.fixture
def db_path():
    """创建临时数据库用于测试"""
    fd, db_file = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield db_file
    if os.path.exists(db_file):
        os.remove(db_file)


@pytest.fixture
def create_test_db(db_path):
    """创建测试数据库表结构"""
    # 这里可以添加初始化逻辑，如果需要的话
    pass
