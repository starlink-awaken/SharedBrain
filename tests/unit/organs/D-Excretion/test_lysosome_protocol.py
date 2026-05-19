from __future__ import annotations

"""
---
Type: Test
Status: Active
Layer: D-Excretion
Owner: '@Prime'
Constraint: '[!!] TEST_COVERAGE'
Summary: Unit tests for LysosomeProtocol — data digestion, toxin neutralization, capacity reclaim
Tags:
- lysosome-protocol
- test
- excretion
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Lysosome Protocol ≡ Test
# 内涵 ≝ {Test, Lysosome, Protocol}
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, TestLysosomeProtocol)}
# 功能 ⊢ {Test_Lysosome, Lysosome_Protocol, Protocol_Init}
# =============================================================================
import json

import pytest

from organs.D_Excretion.organs.lysosome_protocol import LysosomeProtocol

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def lp() -> LysosomeProtocol:
    return LysosomeProtocol(capacity_registry={})


# ---------------------------------------------------------------------------
# digest tests
# ---------------------------------------------------------------------------


def test_digest_returns_dict(lp: LysosomeProtocol) -> None:
    result = lp.digest("hello world")
    assert isinstance(result, dict)


def test_digest_required_keys(lp: LysosomeProtocol) -> None:
    result = lp.digest("test data")
    for key in ("size_bytes", "chunks", "hash", "schema"):
        assert key in result, f"Missing key: {key}"


def test_digest_size_bytes_correct(lp: LysosomeProtocol) -> None:
    data = "hello"
    result = lp.digest(data)
    assert result["size_bytes"] == len(data.encode("utf-8"))


def test_digest_bytes_input(lp: LysosomeProtocol) -> None:
    raw = b"\x00\x01\x02\x03"
    result = lp.digest(raw)
    assert result["size_bytes"] == 4
    assert result["chunks"] >= 1


def test_digest_json_schema_inference(lp: LysosomeProtocol) -> None:
    payload = json.dumps({"name": "Alice", "age": 30})
    result = lp.digest(payload)
    assert result["schema"]["type"] == "json"
    assert "name" in result["schema"]["keys"]


def test_digest_hash_is_sha256(lp: LysosomeProtocol) -> None:
    import hashlib

    data = "deterministic"
    expected = hashlib.sha256(data.encode()).hexdigest()
    result = lp.digest(data)
    assert result["hash"] == expected


def test_digest_chunks_minimum_one(lp: LysosomeProtocol) -> None:
    result = lp.digest("")
    assert result["chunks"] >= 1


# ---------------------------------------------------------------------------
# neutralize tests
# ---------------------------------------------------------------------------


def test_neutralize_filters_harmful(lp: LysosomeProtocol) -> None:
    toxins = [{"user": "alice", "password": "secret123", "role": "admin"}]
    result = lp.neutralize(toxins)
    assert result[0]["password"] == "[REDACTED]"
    assert result[0]["user"] == "alice"


def test_neutralize_keeps_safe_fields(lp: LysosomeProtocol) -> None:
    toxins = [{"name": "Bob", "email": "bob@example.com", "score": 99}]
    result = lp.neutralize(toxins)
    assert result[0]["name"] == "Bob"
    assert result[0]["score"] == 99


def test_neutralize_multiple_toxic_keys(lp: LysosomeProtocol) -> None:
    toxins = [{"token": "abc", "api_key": "xyz", "data": "safe"}]
    result = lp.neutralize(toxins)
    assert result[0]["token"] == "[REDACTED]"
    assert result[0]["api_key"] == "[REDACTED]"
    assert result[0]["data"] == "safe"


def test_neutralize_empty_list(lp: LysosomeProtocol) -> None:
    assert lp.neutralize([]) == []


def test_neutralize_does_not_mutate_original(lp: LysosomeProtocol) -> None:
    original = [{"password": "secret", "name": "test"}]
    lp.neutralize(original)
    # Original should be unchanged
    assert original[0]["password"] == "secret"


# ---------------------------------------------------------------------------
# reclaim_capacity tests
# ---------------------------------------------------------------------------


def test_reclaim_capacity_returns_dict(lp: LysosomeProtocol) -> None:
    result = lp.reclaim_capacity(1024)
    assert isinstance(result, dict)


def test_reclaim_capacity_fields(lp: LysosomeProtocol) -> None:
    result = lp.reclaim_capacity(512)
    assert "released_bytes" in result
    assert "total_reclaimed" in result
    assert "status" in result


def test_reclaim_capacity_accumulates(lp: LysosomeProtocol) -> None:
    lp.reclaim_capacity(100)
    result = lp.reclaim_capacity(200)
    assert result["total_reclaimed"] == 300
    assert result["status"] == "ok"


def test_reclaim_capacity_negative_returns_error(lp: LysosomeProtocol) -> None:
    result = lp.reclaim_capacity(-1)
    assert result["status"] == "error"
