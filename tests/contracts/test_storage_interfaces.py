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
# Test Storage Interfaces ≡ Test
# 内涵 ≝ {Test, Storage, Interfaces}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestStorageInterfaces)}
# 功能 ⊢ {Test_Storage, Storage_Interfaces, Interfaces_Init}
# =============================================================================
import unittest

from nucleus.Z_Microkernel.infrastructure.storage.storage_exceptions import StorageException
from nucleus.Z_Microkernel.organs.microkernel.storage import (
    IBlobProvider,
    IKVProvider,
    IRelationalProvider,
    IStorageProvider,
)


class TestStorageInterfaces(unittest.TestCase):
    def test_abstract_instantiation_fails(self):
        """确保接口不能被直接实例化"""
        with self.assertRaises(TypeError):
            IStorageProvider()
        with self.assertRaises(TypeError):
            IRelationalProvider()
        with self.assertRaises(TypeError):
            IKVProvider()
        with self.assertRaises(TypeError):
            IBlobProvider()

    def test_exceptions_hierarchy(self):
        """测试异常层次结构"""
        from nucleus.Z_Microkernel.infrastructure.storage.storage_exceptions import (
            EntityNotFoundError,
            StorageConnectionError,
        )

        self.assertTrue(issubclass(StorageConnectionError, StorageException))
        self.assertTrue(issubclass(EntityNotFoundError, StorageException))


if __name__ == "__main__":
    unittest.main()
