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
# Test Skill Loader ≡ Test
# 内涵 ≝ {Test, Skill, Loader}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSkillLoader)}
# 功能 ⊢ {Test_Skill, Skill_Loader, Loader_Init}
# =============================================================================


import pytest

from nucleus.Z_Core.L0_Genome.skill_loader import SkillLoader


@pytest.fixture
def loader(tmp_path):
    skills_dir = tmp_path / "skills"
    skills_dir.mkdir()
    # Create a sample .skill file
    skill_file = skills_dir / "test-skill.skill"
    skill_file.write_text("""---
id: test-skill
name: Test Skill
version: 1.0.0
---
# System Prompt
You are a testing assistant.

# Tools
{
  "name": "dummy_tool",
  "description": "A dummy tool",
  "parameters": { "type": "object", "properties": {} }
}
""")
    return SkillLoader(skills_dir=str(skills_dir))

def test_load_skill_metadata(loader):
    """Verify that SkillLoader parses frontmatter correctly."""
    skill = loader.get_skill("test-skill")
    assert skill["id"] == "test-skill"
    assert skill["name"] == "Test Skill"

def test_load_skill_content(loader):
    """Verify that SkillLoader parses prompt and tools."""
    skill = loader.get_skill("test-skill")
    assert "testing assistant" in skill["prompt"]
    assert skill["tools"][0]["name"] == "dummy_tool"

def test_list_skills(loader):
    """Verify that all skills are listed."""
    skills = loader.list_skills()
    assert "test-skill" in [s["id"] for s in skills]

def test_load_invalid_skill_format(loader, tmp_path):
    """Verify handling of invalid skill file format."""
    bad_file = tmp_path / "skills" / "bad.skill"
    bad_file.write_text("No delimiters here")

    skill = loader.get_skill("bad")
    assert skill is None
