# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from importlib import import_module
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONTRACT_PATH = (
    PROJECT_ROOT / "docs/99-internal/05-wip/active/20260529-flagship-research-journey.yaml"
)


def _load_yaml_dict(path: Path) -> dict[str, object]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_flagship_research_journey_contract_ssot_exists_and_has_required_shape() -> None:
    data = _load_yaml_dict(CONTRACT_PATH)

    assert data["journey_id"] == "flagship_research"
    assert data["activation_anchor"] == [
        "bin/bos init",
        "bin/bos doctor",
        "bin/bos daemon start",
        'bin/bos task submit --intent "<research goal>"',
    ]
    assert [entry["project_id"] for entry in data["primary_backplanes"]] == [
        "minerva",
        "sophia",
        "kronos",
        "SSOT",
    ]
    assert [entry["project_id"] for entry in data["supporting_projects"]] == [
        "Agora",
        "gateway",
    ]
    assert data["supporting_growth_surfaces"] == ["mcp", "plugin", "federation"]
    assert data["out_of_scope_projects"] == ["pallas", "ontoderive", "eidos"]


def test_flagship_research_journey_contract_routes_from_architecture_and_active_indexes() -> None:
    architecture_index = (PROJECT_ROOT / "docs/20-architecture/README.md").read_text(
        encoding="utf-8"
    )
    active_index = (PROJECT_ROOT / "docs/99-internal/05-wip/active/README.md").read_text(
        encoding="utf-8"
    )
    companion = (
        PROJECT_ROOT / "docs/20-architecture/55-flagship-research-journey-contract.md"
    ).read_text(encoding="utf-8")

    assert "55-flagship-research-journey-contract.md" in architecture_index
    assert "20260529-flagship-research-journey.yaml" in active_index
    assert "primary_backplanes" in companion
    assert "result_home_fields" in companion


def test_flagship_research_journey_loader_returns_typed_contract() -> None:
    module = import_module("nucleus.Z_Microkernel.organs.flagship_research_journey")
    contract = module.FlagshipResearchJourneyRegistry().load()

    assert isinstance(contract, module.FlagshipResearchJourneyContract)
    assert tuple(ref.project_id for ref in contract.primary_backplanes) == (
        "minerva",
        "sophia",
        "kronos",
        "SSOT",
    )
    assert contract.supporting_growth_surfaces == ("mcp", "plugin", "federation")


def test_flagship_research_journey_loader_validates_project_and_capability_refs() -> None:
    module = import_module("nucleus.Z_Microkernel.organs.flagship_research_journey")
    contract = module.FlagshipResearchJourneyRegistry().load()

    assert tuple(ref.capability_ref for ref in contract.primary_backplanes) == (
        "minerva.research",
        "sophia.symbolic_reasoning",
        "kronos.ingestion",
        "ssot.truth_source",
    )
    assert tuple(contract.out_of_scope_projects) == ("pallas", "ontoderive", "eidos")


def test_flagship_research_journey_registry_matches_primary_chain_research_intent() -> None:
    module = import_module("nucleus.Z_Microkernel.organs.flagship_research_journey")
    registry = module.FlagshipResearchJourneyRegistry()

    matched = registry.match_goal("Run research via Minerva and Sophia, then store truth in SSOT")
    not_matched = registry.match_goal("Show MCP server status")

    assert matched is not None
    assert matched.journey_id == "flagship_research"
    assert not_matched is None
