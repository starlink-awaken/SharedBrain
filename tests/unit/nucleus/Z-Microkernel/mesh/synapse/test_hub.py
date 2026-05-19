from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Runtime coverage for mesh.synapse.hub canonical behavior.
Tags:
  - tests
  - nucleus
  - synapse
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Hub ≡ Test
# 内涵 ≝ {Test, Hub}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHub)}
# 功能 ⊢ {Test_Hub, Init_Test, Validate_Hub}
# =============================================================================



import logging
from pathlib import Path


def _write_synapse_yaml(target_dir: Path, name: str = "demo") -> None:
    (target_dir / f"{name}.yaml").write_text(
        """
tool_id: demo
actions:
  ping:
    command: "echo pong"
""".strip(),
        encoding="utf-8",
    )


def test_synapse_hub_respects_explicit_archetype_dir(tmp_path: Path) -> None:
    from nucleus.Z_Microkernel.mesh.synapse.hub import SynapseHub  # noqa: PLC0415

    archetype_dir = tmp_path / "synapses"
    archetype_dir.mkdir()
    _write_synapse_yaml(archetype_dir)

    hub = SynapseHub(archetype_dir=str(archetype_dir))

    assert hub.archetype_dir == archetype_dir
    assert "demo" in hub.drivers


def test_synapse_hub_skips_invalid_yaml_without_name_error(tmp_path: Path, caplog) -> None:
    from nucleus.Z_Microkernel.mesh.synapse.hub import SynapseHub  # noqa: PLC0415

    archetype_dir = tmp_path / "synapses"
    archetype_dir.mkdir()
    (archetype_dir / "broken.yaml").write_text("tool_id: [", encoding="utf-8")

    with caplog.at_level(logging.INFO):
        hub = SynapseHub(archetype_dir=str(archetype_dir))

    assert hub.drivers == {}
    assert "broken.yaml" in caplog.text
    assert "NameError" not in caplog.text
