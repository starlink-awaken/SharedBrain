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
# Test Migrate To Skill ≡ Test
# 内涵 ≝ {Test, Migrate, To, Skill}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMigrateToSkill)}
# 功能 ⊢ {Test_Migrate, Migrate_To, To_Init}
# =============================================================================

import os

import pytest


@pytest.fixture
def converter_path():
    return "bin/ops/migrate_to_skill.py"

def test_migration_logic(tmp_path):
    """Verify that a Python tool stub can be migrated to a .skill file."""
    # This script will be implemented in Phase 4
    converter_script = "bin/ops/migrate_to_skill.py"

    if not os.path.exists(converter_script):
        pytest.skip("Converter script not yet implemented.")

    # 1. Create a dummy legacy tool
    legacy_dir = tmp_path / "legacy"
    legacy_dir.mkdir()
    tool_file = legacy_dir / "my_tool.py"
    tool_file.write_text("""
def run(query: str):
    \"\"\"My Tool Description.
    Args:
        query: The search query.
    \"\"\"
    return f"Result for {query}"
""")

    # 2. Run migration
    output_dir = tmp_path / "skills"
    output_dir.mkdir()

    # We'll use a direct function call if we import it, or run via subprocess
    import subprocess
    res = subprocess.run(["python3", converter_script, str(tool_file), "--output", str(output_dir)],
                         capture_output=True, text=True)

    assert res.returncode == 0

    # 3. Verify output
    skill_file = output_dir / "my_tool.skill"
    assert skill_file.exists()
    content = skill_file.read_text()
    assert "id: my-tool" in content
    assert "# System Prompt" in content
    assert "My Tool Description" in content
    assert "query" in content
