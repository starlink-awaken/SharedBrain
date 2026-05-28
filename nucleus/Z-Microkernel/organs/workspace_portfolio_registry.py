# ---
# Type: Organ
# Status: ACTIVE
# Version: 1.0.0
# Owner: "@Copilot"
# Layer: L2
# Summary: Loads workspace portfolio project cards from the active registry YAML.
# Authority: docs/99-internal/05-wip/active/20260528-workspace-portfolio-registry.yaml
# ---
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PROJECT_REGISTRY_PATH = (
    PROJECT_ROOT / "docs/99-internal/05-wip/active/20260528-workspace-portfolio-registry.yaml"
)
DEFAULT_CAPABILITY_MAP_PATH = (
    PROJECT_ROOT / "docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml"
)


@dataclass(frozen=True)
class WorkspaceProjectCard:
    project_id: str
    display_name: str
    portfolio_layer: str
    integration_posture: str
    maturity_stage: str
    default_surface: str
    default_entrypoint: str
    capability_refs: tuple[str, ...]
    primary_journey: str
    notes: str


class WorkspacePortfolioRegistry:
    def __init__(
        self,
        project_registry_path: Path = DEFAULT_PROJECT_REGISTRY_PATH,
        capability_map_path: Path = DEFAULT_CAPABILITY_MAP_PATH,
        workspace_root: Path | None = None,
    ) -> None:
        self._project_registry_path = Path(project_registry_path)
        self._capability_map_path = Path(capability_map_path)
        self._workspace_root = Path(workspace_root) if workspace_root else self._discover_workspace_root()
        self._projects = self._load_projects()

    def list_projects(self) -> list[WorkspaceProjectCard]:
        return list(self._projects.values())

    def get_project(self, project_id: str) -> WorkspaceProjectCard:
        try:
            return self._projects[project_id]
        except KeyError as exc:
            raise KeyError(f"Unknown workspace project: {project_id}") from exc

    def resolve_entrypoint(self, project_id: str) -> Path:
        project = self.get_project(project_id)
        return self._resolve_workspace_entrypoint(project.default_entrypoint)

    def _discover_workspace_root(self) -> Path:
        if PROJECT_ROOT.parent.name in {".worktrees", "worktrees"}:
            return PROJECT_ROOT.parents[2]
        return PROJECT_ROOT.parent

    def _load_projects(self) -> dict[str, WorkspaceProjectCard]:
        capability_ids = self._load_capability_ids()
        raw_projects = yaml.safe_load(self._project_registry_path.read_text(encoding="utf-8")) or []
        projects: dict[str, WorkspaceProjectCard] = {}

        for raw_project in raw_projects:
            capability_refs = [str(item) for item in raw_project.get("capability_refs", [])]
            missing_refs = [ref for ref in capability_refs if ref not in capability_ids]
            if missing_refs:
                raise ValueError(
                    f"Unknown capability refs for workspace project {raw_project['project_id']}: "
                    + ", ".join(missing_refs)
                )

            card = WorkspaceProjectCard(
                project_id=str(raw_project["project_id"]),
                display_name=str(raw_project["display_name"]),
                portfolio_layer=str(raw_project["portfolio_layer"]),
                integration_posture=str(raw_project["integration_posture"]),
                maturity_stage=str(raw_project["maturity_stage"]),
                default_surface=str(raw_project["default_surface"]),
                default_entrypoint=str(raw_project["default_entrypoint"]),
                capability_refs=tuple(capability_refs),
                primary_journey=str(raw_project["primary_journey"]),
                notes=str(raw_project["notes"]),
            )
            if card.project_id in projects:
                raise ValueError(f"Duplicate workspace project_id: {card.project_id}")
            entrypoint_path = self._resolve_workspace_entrypoint(card.default_entrypoint)
            if not entrypoint_path.exists():
                raise ValueError(
                    f"Workspace entrypoint for project {card.project_id} does not exist: "
                    f"{card.default_entrypoint}"
                )
            projects[card.project_id] = card

        return projects

    def _resolve_workspace_entrypoint(self, raw_entrypoint: str) -> Path:
        entrypoint = Path(raw_entrypoint)
        if entrypoint.is_absolute():
            raise ValueError(f"Workspace entrypoint must stay within workspace root: {raw_entrypoint}")

        workspace_root = self._workspace_root.resolve()
        resolved = (workspace_root / entrypoint).resolve()
        try:
            resolved.relative_to(workspace_root)
        except ValueError as exc:
            raise ValueError(
                f"Workspace entrypoint must stay within workspace root: {raw_entrypoint}"
            ) from exc
        return resolved

    def _load_capability_ids(self) -> set[str]:
        raw_capabilities = yaml.safe_load(self._capability_map_path.read_text(encoding="utf-8")) or []
        return {str(entry["capability_id"]) for entry in raw_capabilities}
