# ---
# Type: Organ
# Status: ACTIVE
# Version: 1.0.0
# Owner: "@Copilot"
# Layer: L2
# Summary: Loads the flagship research journey contract from the active YAML SSOT.
# Authority: docs/99-internal/05-wip/active/20260529-flagship-research-journey.yaml
# ---
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from nucleus.Z_Microkernel.organs.workspace_portfolio_registry import WorkspacePortfolioRegistry

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_FLAGSHIP_JOURNEY_PATH = (
    PROJECT_ROOT / "docs/99-internal/05-wip/active/20260529-flagship-research-journey.yaml"
)


@dataclass(frozen=True)
class JourneyProjectRef:
    project_id: str
    capability_ref: str
    role: str


@dataclass(frozen=True)
class FlagshipResearchJourneyContract:
    journey_id: str
    display_name: str
    activation_anchor: tuple[str, ...]
    primary_backplanes: tuple[JourneyProjectRef, ...]
    supporting_projects: tuple[JourneyProjectRef, ...]
    supporting_growth_surfaces: tuple[str, ...]
    result_home_fields: tuple[str, ...]
    failure_modes: tuple[str, ...]
    out_of_scope_projects: tuple[str, ...]


class FlagshipResearchJourneyRegistry:
    def __init__(
        self,
        contract_path: Path = DEFAULT_FLAGSHIP_JOURNEY_PATH,
        portfolio_registry: WorkspacePortfolioRegistry | None = None,
    ) -> None:
        self._contract_path = Path(contract_path)
        self._portfolio_registry = portfolio_registry or WorkspacePortfolioRegistry()

    def load(self) -> FlagshipResearchJourneyContract:
        data = yaml.safe_load(self._contract_path.read_text(encoding="utf-8")) or {}
        return FlagshipResearchJourneyContract(
            journey_id=str(data["journey_id"]),
            display_name=str(data["display_name"]),
            activation_anchor=tuple(str(item) for item in data["activation_anchor"]),
            primary_backplanes=self._load_project_refs(data["primary_backplanes"]),
            supporting_projects=self._load_project_refs(data["supporting_projects"]),
            supporting_growth_surfaces=tuple(
                str(item) for item in data["supporting_growth_surfaces"]
            ),
            result_home_fields=tuple(str(item) for item in data["result_home_fields"]),
            failure_modes=tuple(str(item) for item in data["failure_modes"]),
            out_of_scope_projects=self._load_project_ids(data["out_of_scope_projects"]),
        )

    def match_goal(self, goal: str) -> FlagshipResearchJourneyContract | None:
        goal_norm = goal.casefold().strip()
        if not goal_norm:
            return None
        contract = self.load()
        primary_hits = sum(
            1 for ref in contract.primary_backplanes if ref.project_id.casefold() in goal_norm
        )
        has_research_marker = any(
            marker in goal_norm
            for marker in ("research", "evidence", "citation", "citations", "truth")
        )
        if primary_hits >= 2 or (primary_hits >= 1 and has_research_marker):
            return contract
        return None

    def _load_project_refs(self, entries: list[dict[str, object]]) -> tuple[JourneyProjectRef, ...]:
        refs: list[JourneyProjectRef] = []
        for entry in entries:
            project_id = str(entry["project_id"])
            capability_ref = str(entry["capability_ref"])
            role = str(entry["role"])
            project = self._portfolio_registry.get_project(project_id)
            if capability_ref not in project.capability_refs:
                raise ValueError(
                    f"Journey capability_ref {capability_ref} is not declared on project {project_id}"
                )
            refs.append(
                JourneyProjectRef(
                    project_id=project_id,
                    capability_ref=capability_ref,
                    role=role,
                )
            )
        return tuple(refs)

    def _load_project_ids(self, entries: list[object]) -> tuple[str, ...]:
        project_ids: list[str] = []
        for entry in entries:
            project_id = str(entry)
            project_ids.append(project_id)
        return tuple(project_ids)
