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
# Test Archetype Store ≡ Test
# 内涵 ≝ {Test, Archetype, Store}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestArchetypeStore)}
# 功能 ⊢ {Test_Archetype, Archetype_Store, Store_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: test
# status: active
# ---

import threading

import pytest


@pytest.fixture()
def store(tmp_path):
    """Create an ArchetypeStore backed by a temp directory."""
    from organs.D_Genesis.organs.archetype_store import ArchetypeStore

    db = str(tmp_path / "test_archetypes.db")
    fs = str(tmp_path / "fs")
    s = ArchetypeStore(db_path=db, fs_root=fs)
    yield s
    s.close()


def _sample(name: str = "sample", score: float = 3.5) -> dict:
    return {
        "id": name,
        "origin_vision": "v1",
        "performance_score": score,
        "knowledge_tags": ["auto_solidified"],
    }


# ── Tests ─────────────────────────────────────────────────────────────────────


def test_save_and_load(store):
    """Roundtrip: save then load returns equivalent data."""
    content = _sample("arch_alpha")
    assert store.save("arch_alpha", content) is True

    loaded = store.load("arch_alpha")
    assert loaded is not None
    assert loaded["archetype_id"] == "arch_alpha"
    assert loaded["source"] == "evolution"
    assert loaded["content_exists"] is True
    assert loaded["meta"]["performance_score"] == 3.5


def test_list_archetypes(store):
    """Saving 3 archetypes, list returns all."""
    for i in range(3):
        store.save(f"arch_{i}", _sample(f"arch_{i}"))

    items = store.list_archetypes()
    assert len(items) == 3
    ids = {it["archetype_id"] for it in items}
    assert ids == {"arch_0", "arch_1", "arch_2"}


def test_load_all_on_boot(tmp_path):
    """Archetypes persist across new ArchetypeStore instances."""
    from organs.D_Genesis.organs.archetype_store import ArchetypeStore

    db = str(tmp_path / "boot.db")
    fs = str(tmp_path / "boot_fs")

    s1 = ArchetypeStore(db_path=db, fs_root=fs)
    s1.save("boot_arch", _sample("boot_arch"))
    s1.close()

    s2 = ArchetypeStore(db_path=db, fs_root=fs)
    items = s2.load_all_on_boot()
    assert len(items) == 1
    assert items[0]["archetype_id"] == "boot_arch"
    s2.close()


def test_delete(store):
    """Save then delete — verify gone."""
    store.save("to_delete", _sample("to_delete"))
    assert store.exists("to_delete") is True

    assert store.delete("to_delete") is True
    assert store.exists("to_delete") is False
    assert store.load("to_delete") is None


def test_exists(store):
    """Check presence before and after save."""
    assert store.exists("phantom") is False
    store.save("phantom", _sample("phantom"))
    assert store.exists("phantom") is True


def test_save_with_source(store):
    """Filter list by source tag."""
    store.save("a1", _sample("a1"), source="evolution")
    store.save("a2", _sample("a2"), source="manual")
    store.save("a3", _sample("a3"), source="evolution")

    evo = store.list_archetypes(source="evolution")
    assert len(evo) == 2
    assert all(it["source"] == "evolution" for it in evo)

    manual = store.list_archetypes(source="manual")
    assert len(manual) == 1
    assert manual[0]["archetype_id"] == "a2"


def test_concurrent_saves(store):
    """Thread safety: concurrent saves must not corrupt the database."""
    errors: list[Exception] = []

    def _save(idx: int):
        try:
            store.save(f"concurrent_{idx}", _sample(f"concurrent_{idx}"))
        except Exception as exc:  # noqa: BLE001
            errors.append(exc)

    threads = [threading.Thread(target=_save, args=(i,)) for i in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert errors == [], f"Errors during concurrent saves: {errors}"
    items = store.list_archetypes()
    assert len(items) == 20
