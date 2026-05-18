from __future__ import annotations

"""
---
Type: test
Status: ACTIVE
Layer: L0
Summary: 'Unit tests for Schema Version Registry'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Schema Version Registry ≡ Test
# 内涵 ≝ {Test, Schema, Version, Registry}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSchemaVersionRegistry)}
# 功能 ⊢ {Test_Schema, Schema_Version, Version_Init}
# =============================================================================


import pytest

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.schema_version_registry import (
    MigrationPath,
    SchemaVersionRegistry,
)


class TestSchemaVersionRegistration:

    def test_registry_is_not_a_base_membrane_consumer(self) -> None:
        reg = SchemaVersionRegistry()
        assert not isinstance(reg, BaseMembrane)

    def test_register_version(self) -> None:
        reg = SchemaVersionRegistry()
        reg.register_version("events", "1.0.0")
        assert ("events", "1.0.0") in reg._versions
        sv = reg._versions[("events", "1.0.0")]
        assert sv.schema_name == "events"
        assert sv.version == "1.0.0"
        assert sv.status == "active"

    def test_register_duplicate_version(self) -> None:
        reg = SchemaVersionRegistry()
        reg.register_version("events", "1.0.0")
        reg.register_version("events", "1.0.0")
        assert reg._versions[("events", "1.0.0")].status == "active"


class TestSchemaVersionDeprecation:

    def test_deprecate_version(self) -> None:
        reg = SchemaVersionRegistry()
        reg.register_version("events", "1.0.0")
        reg.deprecate_version("events", "1.0.0", successor="2.0.0")
        sv = reg._versions[("events", "1.0.0")]
        assert sv.status == "deprecated"
        assert sv.successor == "2.0.0"
        assert sv.deprecated_at is not None

    def test_deprecate_nonexistent_raises(self) -> None:
        reg = SchemaVersionRegistry()
        with pytest.raises(ValueError, match="not found"):
            reg.deprecate_version("events", "9.9.9", successor="10.0.0")


class TestGetActiveVersion:

    def test_get_active_version(self) -> None:
        reg = SchemaVersionRegistry()
        reg.register_version("events", "1.0.0")
        reg.register_version("events", "2.0.0")
        assert reg.get_active_version("events") == "2.0.0"

    def test_get_active_version_none(self) -> None:
        reg = SchemaVersionRegistry()
        assert reg.get_active_version("nonexistent") is None


class TestCompatibility:

    def test_is_compatible_active(self) -> None:
        reg = SchemaVersionRegistry()
        reg.register_version("events", "1.0.0")
        assert reg.is_compatible("events", "1.0.0") is True

    def test_is_compatible_deprecated(self) -> None:
        reg = SchemaVersionRegistry()
        reg.register_version("events", "1.0.0")
        reg.deprecate_version("events", "1.0.0", successor="2.0.0")
        assert reg.is_compatible("events", "1.0.0") is True

    def test_is_compatible_retired(self) -> None:
        reg = SchemaVersionRegistry()
        reg.register_version("events", "1.0.0")
        reg.retire_version("events", "1.0.0")
        assert reg.is_compatible("events", "1.0.0") is False


class TestRetireVersion:

    def test_retire_version(self) -> None:
        reg = SchemaVersionRegistry()
        reg.register_version("events", "1.0.0")
        reg.retire_version("events", "1.0.0")
        assert reg._versions[("events", "1.0.0")].status == "retired"

    def test_retire_nonexistent_raises(self) -> None:
        reg = SchemaVersionRegistry()
        with pytest.raises(ValueError, match="not found"):
            reg.retire_version("events", "9.9.9")


class TestMigrationPath:

    def test_migration_path_direct(self) -> None:
        reg = SchemaVersionRegistry()
        mp = MigrationPath(
            from_version="1.0.0",
            to_version="2.0.0",
            migration_fn=lambda x: x,
        )
        reg.register_migration(mp, schema_name="events")
        result = reg.get_migration_path("events", "1.0.0", "2.0.0")
        assert len(result) == 1
        assert result[0].from_version == "1.0.0"
        assert result[0].to_version == "2.0.0"

    def test_migration_path_multi_hop(self) -> None:
        reg = SchemaVersionRegistry()
        mp_ab = MigrationPath(
            from_version="1.0.0",
            to_version="2.0.0",
            migration_fn=lambda x: x,
        )
        mp_bc = MigrationPath(
            from_version="2.0.0",
            to_version="3.0.0",
            migration_fn=lambda x: x,
        )
        reg.register_migration(mp_ab, schema_name="events")
        reg.register_migration(mp_bc, schema_name="events")
        result = reg.get_migration_path("events", "1.0.0", "3.0.0")
        assert len(result) == 2
        assert result[0].from_version == "1.0.0"
        assert result[0].to_version == "2.0.0"
        assert result[1].from_version == "2.0.0"
        assert result[1].to_version == "3.0.0"

    def test_migration_path_not_found(self) -> None:
        reg = SchemaVersionRegistry()
        result = reg.get_migration_path("events", "1.0.0", "5.0.0")
        assert result == []
