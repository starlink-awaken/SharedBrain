from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 0.0.1
Owner: '@Copilot'
Layer: L3
Domain: D-Memory
Summary: 'Regression tests for HoloMemory SQLite journal-mode concurrency'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

import sys
import threading
import types

import pytest


def _build_sentence_transformers_stub() -> types.ModuleType:
    sentence_transformers = types.ModuleType("sentence_transformers")

    class SentenceTransformer:  # pragma: no cover - import stub for optional dependency
        def __init__(self, *_args: object, **_kwargs: object) -> None:
            pass

        def encode(self, _text: object) -> None:
            return None

    sentence_transformers.SentenceTransformer = SentenceTransformer
    return sentence_transformers


@pytest.fixture(autouse=True)
def _stub_sentence_transformers(monkeypatch):
    monkeypatch.setitem(sys.modules, "sentence_transformers", _build_sentence_transformers_stub())

    try:
        from organs.D_Memory.organs.embedding_engine import EmbeddingEngine
    except ImportError:
        yield
        return

    EmbeddingEngine._instance = None
    EmbeddingEngine._model = None
    yield
    EmbeddingEngine._instance = None
    EmbeddingEngine._model = None


@pytest.fixture
def holo_memory_cls(_stub_sentence_transformers):
    from organs.D_Memory.organs.holo_memory import HoloMemory

    return HoloMemory


def test_holo_memory_connection_uses_provider_journal_mode(tmp_path, holo_memory_cls) -> None:
    memory = holo_memory_cls(str(tmp_path / "memory.db"))

    provider, conn = memory._open_connection()  # noqa: SLF001
    try:
        assert conn.execute("PRAGMA journal_mode").fetchone()[0].lower() == "wal"
        assert conn.execute("PRAGMA synchronous").fetchone()[0] == 1
        assert conn.execute("PRAGMA busy_timeout").fetchone()[0] == 30000
        assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    finally:
        provider.disconnect()


def test_concurrent_ltm_reads_do_not_raise_database_locked(tmp_path, holo_memory_cls) -> None:
    memory = holo_memory_cls(str(tmp_path / "memory.db"))
    for index in range(5):
        memory.write(f"stable-key-{index}", f"stable-value-{index}", sacred=True)
        memory.consolidate(f"stable-key-{index}")

    barrier = threading.Barrier(12)
    errors: list[Exception] = []
    errors_lock = threading.Lock()

    def reader() -> None:
        try:
            barrier.wait()
            for _ in range(100):
                assert memory.read("stable-key-1") == "stable-value-1"
        except Exception as exc:  # noqa: BLE001
            with errors_lock:
                errors.append(exc)

    threads = [threading.Thread(target=reader) for _ in range(12)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert not errors
