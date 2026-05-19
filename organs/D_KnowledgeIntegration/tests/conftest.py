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
# Conftest ≡ Test
# 内涵 ≝ {Conftest}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Conftest)}
# 功能 ⊢ {Init_Conftest, Execute_Conftest, Validate_Conftest}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: test
# ---
"""
pytest配置和fixtures

为D_KnowledgeIntegration提供测试基础设施。
"""


import logging
import tempfile
from collections.abc import Generator
from pathlib import Path

import pytest

_log = logging.getLogger(__name__)


def pytest_configure(config: pytest.Config) -> None:
    """配置pytest标记"""
    config.addinivalue_line("markers", "asyncio: mark test as an asyncio test")
    config.addinivalue_line("markers", "integration: mark test as integration test")
    config.addinivalue_line("markers", "slow: mark test as slow test")


@pytest.fixture
def temp_dir() -> Generator[Path]:
    """临时目录fixture"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def temp_db(temp_dir: Path) -> Path:
    """临时数据库fixture - 同步版本"""
    db_path = temp_dir / "test.db"
    # 创建空文件模拟数据库
    db_path.touch()
    yield db_path
    # 清理
    if db_path.exists():
        db_path.unlink()


@pytest.fixture
def mock_factgraph() -> object:
    """Mock FactGraph fixture"""

    class MockFactGraph:
        def __init__(self, db_path: str | None = None) -> None:
            self.data = []

        def add_fact(self, sub: str, pred: str, obj: str, metadata: dict = None) -> str:
            fact_id = f"{sub}_{pred}_{obj}"
            self.data.append((sub, pred, obj, metadata or {}))
            return fact_id

        def add_facts(self, facts: list, _remote_sync: bool = False) -> list:
            ids = []
            for sub, pred, obj, metadata in facts:
                ids.append(self.add_fact(sub, pred, obj, metadata))
            return ids

        def query(self, sub: str = None, pred: str = None, obj: str = None) -> list:
            results = []
            for s, p, o, m in self.data:
                if sub and s != sub:
                    continue
                if pred and p != pred:
                    continue
                if obj and o != obj:
                    continue
                results.append({"sub": s, "pred": p, "obj": o, "metadata": m})
            return results

        def recursive_query(self, start_node: str, max_depth: int = 5) -> list:
            # 简化实现
            return self.query(sub=start_node)

    return MockFactGraph()


@pytest.fixture
def sample_knowledge() -> list[dict[str, object]]:
    """示例知识数据fixture"""
    return [
        {
            "id": 1,
            "uri": "https://example.com/article1",
            "title": "Test Article 1",
            "body": "This is a test article about knowledge integration.",
            "metadata": {"category": "documentation"},
            "quality_score": 0.8,
            "harvested_at": "2025-03-18T00:00:00Z",
        },
        {
            "id": 2,
            "uri": "https://example.com/article2",
            "title": "Test Article 2",
            "body": "Another test article for testing purposes.",
            "metadata": {"category": "research"},
            "quality_score": 0.9,
            "harvested_at": "2025-03-18T01:00:00Z",
        },
    ]
