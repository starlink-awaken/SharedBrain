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
"""
from __future__ import annotations

import sys
import pytest


_FLAT_MODULES = ("uri_router", "rwlock", "metrics")


@pytest.fixture(autouse=True)
def _clear_flat_module_cache() -> None:
    """Remove bare-name module cache entries before and after each test."""
    for name in _FLAT_MODULES:
        sys.modules.pop(name, None)
    yield
    for name in _FLAT_MODULES:
        sys.modules.pop(name, None)
