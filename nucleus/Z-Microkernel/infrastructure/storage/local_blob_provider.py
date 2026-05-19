from __future__ import annotations

"""
---
Type: Provider
Status: Active
Layer: L2
Summary: Local filesystem blob storage provider implementing IBlobProvider interface
Owner: bos-core
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Local Blob Provider ≡ Module
# 内涵 ≝ {Local, Blob, Provider}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, LocalBlobProvider)}
# 功能 ⊢ {Local_Blob, Blob_Provider, Provider_Init}
# =============================================================================
import logging
import os

from nucleus.Z_Spore.interfaces.storage import IBlobProvider

from .storage_exceptions import EntityNotFoundError, StorageConnectionError

_log = logging.getLogger(__name__)


class LocalFSBlobPlugin(IBlobProvider):
    """
    底层基于本地文件系统的 IBlobProvider 实现。
    """

    def __init__(self, base_dir: str):
        self.base_dir = os.path.abspath(base_dir)

    def connect(self) -> None:
        try:
            os.makedirs(self.base_dir, exist_ok=True)
        except OSError as e:
            raise StorageConnectionError(
                f"Failed to create blob storage dir {self.base_dir}: {e}"
            ) from e

    def disconnect(self) -> None:
        pass

    def is_healthy(self) -> bool:
        return os.path.exists(self.base_dir) and os.access(self.base_dir, os.W_OK)

    def _get_full_path(self, path: str) -> str:
        full_path = os.path.join(self.base_dir, path)
        if not os.path.abspath(full_path).startswith(self.base_dir):
            raise ValueError(f"Path traversal detected: {path}")
        return full_path

    def write_blob(self, path: str, data: bytes) -> str:
        full_path = self._get_full_path(path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "wb") as f:
            f.write(data)
        return f"local://{path}"

    def read_blob(self, path: str) -> bytes | None:
        full_path = self._get_full_path(path)
        if not os.path.exists(full_path):
            raise EntityNotFoundError(f"Blob not found: {path}")
        with open(full_path, "rb") as f:
            return f.read()

    def delete_blob(self, path: str) -> bool:
        full_path = self._get_full_path(path)
        if os.path.exists(full_path):
            os.remove(full_path)
            return True
        return False
