# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---
from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass
class DistillResult:
    archetype_id: str
    success: bool
    output_path: str = ""
    errors: list[str] = field(default_factory=list)
    template_size: int = 0


class SporeDistiller:
    """Converts validated archetypes into executable DNA templates for Z-Spore."""

    REQUIRED_KEYS = ("patterns", "name")

    def __init__(self, archetype_store=None, output_dir: str | None = None):
        self._store = archetype_store
        self._output_dir = output_dir or "nucleus/Z-Spore/dna/distilled"

    def _ensure_output_dir(self) -> Path:
        p = Path(self._output_dir)
        p.mkdir(parents=True, exist_ok=True)
        return p

    def validate_archetype(self, archetype: dict) -> tuple[bool, list[str]]:
        errors: list[str] = []
        if not isinstance(archetype, dict):
            return False, ["Archetype must be a dict"]
        for key in self.REQUIRED_KEYS:
            if key not in archetype:
                errors.append(f"Missing required key: {key}")
        if "patterns" in archetype:
            if not isinstance(archetype["patterns"], list):
                errors.append("'patterns' must be a list")
            elif len(archetype["patterns"]) == 0:
                errors.append("'patterns' must not be empty")
        return len(errors) == 0, errors

    def _generate_dna_template(self, archetype_id: str, archetype: dict) -> str:
        template = {
            "dna_template": {
                "id": archetype_id,
                "name": archetype.get("name", archetype_id),
                "version": hashlib.sha256(str(archetype).encode()).hexdigest()[:12],
                "generated_at": time.time(),
                "source": "spore_distillation",
                "patterns": archetype.get("patterns", []),
                "dependencies": archetype.get("dependencies", []),
                "constraints": archetype.get("constraints", {}),
                "code_template": archetype.get("code_samples", archetype.get("code_template", "")),
                "metadata": {
                    k: v for k, v in archetype.items()
                    if k not in ("patterns", "dependencies", "constraints", "code_samples", "code_template", "name")
                },
            }
        }
        return yaml.dump(template, default_flow_style=False, allow_unicode=True, sort_keys=False)

    def distill(self, archetype_id: str, archetype: dict | None = None) -> DistillResult:
        if archetype is None and self._store is not None:
            archetype = self._store.load(archetype_id)
        if archetype is None:
            return DistillResult(archetype_id=archetype_id, success=False, errors=["Archetype not found"])

        valid, errors = self.validate_archetype(archetype)
        if not valid:
            return DistillResult(archetype_id=archetype_id, success=False, errors=errors)

        out_dir = self._ensure_output_dir()
        content = self._generate_dna_template(archetype_id, archetype)
        out_path = out_dir / f"{archetype_id}.yaml"
        out_path.write_text(content, encoding="utf-8")

        return DistillResult(
            archetype_id=archetype_id,
            success=True,
            output_path=str(out_path),
            template_size=len(content),
        )

    def batch_distill(self, archetypes: dict[str, dict] | None = None, source: str = "evolution") -> list[DistillResult]:
        if archetypes is not None:
            return [self.distill(aid, data) for aid, data in archetypes.items()]
        if self._store is not None:
            items = self._store.list_archetypes(source=source)
            results = []
            for item in items:
                aid = item.get("archetype_id", item.get("id", ""))
                data = self._store.load(aid)
                if data:
                    results.append(self.distill(aid, data))
            return results
        return []
