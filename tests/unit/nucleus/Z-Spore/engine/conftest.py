"""
---
Type: TestFixture
Status: ACTIVE
Layer: test
---
Conftest for Z-Spore engine unit tests.

Clears flat-import module cache entries before each test to prevent
cross-test state pollution when the full suite runs. Tests in this
directory use ``sys.path.insert`` + bare ``import uri_router`` which
causes ``sys.modules`` cache collisions with package-qualified imports
loaded earlier in the session.

Also clears the Microkernel uri_router so the Z-Spore proxy re-imports
fresh each time — preventing LazyURIRouterProxy state from leaking.
"""
from __future__ import annotations

import sys
import pytest


_FLAT_MODULES = ("uri_router", "rwlock", "metrics")

# Package-qualified modules that must also be evicted so the Z-Spore proxy
# always does a fresh delegation import (prevents LazyProxy being exposed
# when nucleus is already loaded by earlier tests in the full suite).
_PACKAGE_MODULES = (
    "nucleus.Z_Microkernel.mesh.routing.uri_router",
)


@pytest.fixture(autouse=True)
def _clear_flat_module_cache() -> None:
    """Remove bare-name + microkernel module cache entries before/after each test."""
    for name in (*_FLAT_MODULES, *_PACKAGE_MODULES):
        sys.modules.pop(name, None)
    yield
    for name in (*_FLAT_MODULES, *_PACKAGE_MODULES):
        sys.modules.pop(name, None)
