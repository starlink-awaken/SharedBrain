import unittest

from nucleus.Z_Microkernel.engine.storage_exceptions import StorageException
from nucleus.Z_Microkernel.interfaces.storage import (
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
        from nucleus.Z_Microkernel.engine.storage_exceptions import (
            EntityNotFoundError,
            StorageConnectionError,
        )

        self.assertTrue(issubclass(StorageConnectionError, StorageException))
        self.assertTrue(issubclass(EntityNotFoundError, StorageException))


if __name__ == "__main__":
    unittest.main()
