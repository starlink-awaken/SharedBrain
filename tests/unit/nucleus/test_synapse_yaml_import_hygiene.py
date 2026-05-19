from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrails for API client synapse YAML commands.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Synapse Yaml Import Hygiene ≡ Test
# 内涵 ≝ {Test, Synapse, Yaml, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSynapseYamlImportHygiene)}
# 功能 ⊢ {Test_Synapse, Synapse_Yaml, Yaml_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def test_api_synapse_yaml_commands_use_canonical_package_imports() -> None:
    targets = (
        PROJECT_ROOT / "nucleus/Z-Spore/archetypes/synapses/fs_monitor.yaml",
        PROJECT_ROOT / "nucleus/Z-Spore/archetypes/synapses/unified/converted_synapses.yaml",
    )

    required_snippets = (
        "from organs.D_Execution.organs.github_api_client import GitHubAPIClient",
        "from organs.D_Execution.organs.npm_api_client import NPMAPIClient",
        "from organs.D_Execution.organs.pypi_api_client import PyPIAPIClient",
    )
    forbidden_snippets = (
        "sys.path.insert(",
        "from github_api_client import GitHubAPIClient",
        "from npm_api_client import NPMAPIClient",
        "from pypi_api_client import PyPIAPIClient",
    )

    for path in targets:
        source = path.read_text(encoding="utf-8")
        for snippet in required_snippets:
            assert snippet in source, f"{path.name} missing {snippet!r}"
        for snippet in forbidden_snippets:
            assert snippet not in source, f"{path.name} still contains {snippet!r}"
