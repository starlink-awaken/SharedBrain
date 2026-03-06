import logging

_log = logging.getLogger(__name__)


"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for conftest.py'
Tags:
- auto-metadata
---
"""

"""
pytest 配置文件
"""


def pytest_configure(config):
    """配置 pytest"""
    config.addinivalue_line("markers", "asyncio: mark test as an asyncio test")
