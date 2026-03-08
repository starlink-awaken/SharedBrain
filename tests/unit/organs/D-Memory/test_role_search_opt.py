import pytest
import os
import sys
from pathlib import Path

# Ensure imports
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "organs/D-Memory/organs"))

from role_manager import RoleManager
from role_profile import RoleType

def test_optimized_role_search(bos_sandbox):
    """验证优化的角色搜索逻辑"""
    db_path = str(bos_sandbox / "roles.db")
    manager = RoleManager(db_path)
    
    pers = {
        "traits": ["logical"],
        "communication_style": "direct",
        "decision_making": "rational",
        "expertise_areas": ["architecture"],
        "work_style": "organized"
    }
    
    perms = {
        "access_level": 10,
        "allowed_operations": ["*"],
        "resource_quota": {"cpu": 100},
        "domain_access": ["*"]
    }
    
    # 创建一些测试角色
    manager.create_role(
        name="Alpha Architect",
        role_type=RoleType.ARCHITECT,
        personality=pers,
        permissions=perms
    )
    manager.create_role(
        name="Beta Builder",
        role_type=RoleType.DEVELOPER,
        personality=pers,
        permissions=perms
    )
    
    # 搜索
    results = manager.search_roles("Alpha")
    assert len(results) == 1
    assert results[0].name == "Alpha Architect"
    
    results2 = manager.search_roles("Builder")
    assert len(results2) == 1
    assert results2[0].name == "Beta Builder"
    
    results3 = manager.search_roles("NotExisting")
    assert len(results3) == 0

if __name__ == "__main__":
    pytest.main([__file__])
