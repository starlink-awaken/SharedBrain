"""
pytest 配置文件
"""
import pytest


def pytest_configure(config):
    """配置 pytest"""
    config.addinivalue_line(
        "markers", "asyncio: mark test as an asyncio test"
    )
