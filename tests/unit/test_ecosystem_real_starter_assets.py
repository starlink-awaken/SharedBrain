from __future__ import annotations

import json
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ECOSYSTEM_LANDING = PROJECT_ROOT / "demos/examples/ecosystem/README.md"
MCP_STARTER = PROJECT_ROOT / "demos/examples/ecosystem/mcp_minimal"
FED_STARTER = PROJECT_ROOT / "demos/examples/ecosystem/federation_single_node"


def test_mcp_starter_contains_required_files() -> None:
    assert ECOSYSTEM_LANDING.is_file()
    assert MCP_STARTER.is_dir()
    assert (MCP_STARTER / "README.md").is_file()
    assert (MCP_STARTER / "resources_list_request.json").is_file()
    assert (MCP_STARTER / "prompts_get_request.json").is_file()


def test_federation_starter_contains_required_files() -> None:
    assert FED_STARTER.is_dir()
    assert (FED_STARTER / "README.md").is_file()
    assert (FED_STARTER / "single_node_checklist.yaml").is_file()


def test_mcp_starter_requests_are_valid_json() -> None:
    resources_path = MCP_STARTER / "resources_list_request.json"
    prompts_path = MCP_STARTER / "prompts_get_request.json"

    assert resources_path.is_file()
    assert prompts_path.is_file()

    resources_req = json.loads(resources_path.read_text(encoding="utf-8"))
    prompts_req = json.loads(prompts_path.read_text(encoding="utf-8"))
    assert resources_req["method"] == "resources/list"
    assert prompts_req["method"] == "prompts/get"
    assert prompts_req["params"]["name"] == "bos_query"


def test_federation_checklist_is_valid_yaml() -> None:
    checklist_path = FED_STARTER / "single_node_checklist.yaml"
    assert checklist_path.is_file()

    payload = yaml.safe_load(checklist_path.read_text(encoding="utf-8"))
    assert payload["surface"] == "federation"
    assert payload["default_tier"] == "single-node"
    assert payload["journey_id"] == "federation-min-supported-journey"


def test_ecosystem_landing_routes_all_three_surfaces_honestly() -> None:
    content = ECOSYSTEM_LANDING.read_text(encoding="utf-8")

    assert "config/plugins/examples/file_reader/" in content
    assert "demos/examples/ecosystem/mcp_minimal/" in content
    assert "demos/examples/ecosystem/federation_single_node/" in content
    assert "runtime core path" in content.lower()
