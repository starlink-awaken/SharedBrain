
from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for test_req_manager.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Req Manager ≡ Test
# 内涵 ≝ {Test, Req, Manager}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, TestReqManager)}
# 功能 ⊢ {Test_Req, Req_Manager, Manager_Init}
# =============================================================================


"""需求管理器测试"""

import logging
import sys
import tempfile
from pathlib import Path
from unittest import TestCase

_log = logging.getLogger(__name__)

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from organs.D_Logos.organs.req_manager import (
    RequirementManager,
    RequirementStatus,
    RequirementType,
)


class TestRequirementManager(TestCase):
    """需求管理器测试"""

    def setUp(self):
        """设置测试"""
        self.temp_dir = tempfile.mkdtemp()
        self.root = Path(self.temp_dir)

    def tearDown(self):
        """清理测试"""
        import shutil

        shutil.rmtree(self.temp_dir)

    def test_create_requirement(self):
        """测试创建需求"""
        manager = RequirementManager(self.root)

        req = manager.create_requirement(
            title="测试需求",
            req_type=RequirementType.FUNCTIONAL,
            description="这是一个测试需求",
            priority="P0",
        )

        self.assertIsNotNone(req)
        self.assertEqual(req.title, "测试需求")
        self.assertEqual(req.type, RequirementType.FUNCTIONAL)
        self.assertEqual(req.status, RequirementStatus.DRAFT)
        self.assertEqual(req.priority, "P0")
        self.assertIn(req.id, manager.requirements)

    def test_save_and_load_requirements(self):
        """测试保存和加载需求"""
        # 创建并保存需求
        manager1 = RequirementManager(self.root)
        req1 = manager1.create_requirement(
            title="需求1",
            req_type=RequirementType.FUNCTIONAL,
            description="描述1",
        )
        req2 = manager1.create_requirement(
            title="需求2",
            req_type=RequirementType.TECHNICAL,
            description="描述2",
        )
        manager1.save_requirements()

        # 重新加载
        manager2 = RequirementManager(self.root)
        manager2.load_requirements()

        self.assertEqual(len(manager2.requirements), 2)
        self.assertIn(req1.id, manager2.requirements)
        self.assertIn(req2.id, manager2.requirements)

        loaded1 = manager2.requirements[req1.id]
        self.assertEqual(loaded1.title, "需求1")
        self.assertEqual(loaded1.type, RequirementType.FUNCTIONAL)

    def test_update_requirement(self):
        """测试更新需求"""
        manager = RequirementManager(self.root)
        req = manager.create_requirement(
            title="初始标题",
            req_type=RequirementType.FUNCTIONAL,
            description="初始描述",
        )

        updated = manager.update_requirement(
            req.id,
            title="新标题",
            description="新描述",
        )

        self.assertIsNotNone(updated)
        self.assertEqual(updated.title, "新标题")
        self.assertEqual(updated.description, "新描述")

    def test_link_to_code(self):
        """测试关联到代码"""
        manager = RequirementManager(self.root)
        req = manager.create_requirement(
            title="测试需求",
            req_type=RequirementType.FUNCTIONAL,
            description="描述",
        )

        success = manager.link_to_code(req.id, "module.function")

        self.assertTrue(success)
        self.assertIn("module.function", req.related_code_entities)

    def test_change_status(self):
        """测试变更状态"""
        manager = RequirementManager(self.root)
        req = manager.create_requirement(
            title="测试需求",
            req_type=RequirementType.FUNCTIONAL,
            description="描述",
        )

        updated = manager.change_status(req.id, RequirementStatus.REVIEW)

        self.assertIsNotNone(updated)
        self.assertEqual(updated.status, RequirementStatus.REVIEW)

    def test_get_traceability_matrix(self):
        """测试获取追踪矩阵"""
        manager = RequirementManager(self.root)
        req1 = manager.create_requirement("需求1", RequirementType.FUNCTIONAL, "d1")
        manager.create_requirement("需求2", RequirementType.TECHNICAL, "d2")

        manager.link_to_code(req1.id, "func1")
        manager.link_to_code(req1.id, "func2")
        manager.change_status(req1.id, RequirementStatus.IMPLEMENTED)

        matrix = manager.get_traceability_matrix()

        self.assertEqual(len(matrix.requirements), 2)
        self.assertIn(req1.id, matrix.code_links)
        self.assertEqual(len(matrix.code_links[req1.id]), 2)
        self.assertGreater(matrix.coverage, 0)


if __name__ == "__main__":
    import sys
    import unittest

    sys.path.insert(0, str(Path(__file__).parent.parent.parent))
    unittest.main()
