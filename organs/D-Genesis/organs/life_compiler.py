"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

from __future__ import annotations

import hashlib
import json
import logging
import shutil
import time
from dataclasses import dataclass, field
from pathlib import Path

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    BaseMembrane = object  # type: ignore[misc,assignment]

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Genesis_Organ ≡ Evolution_Engine
# 内涵 ≝ {Evolve, Create, Transform}
# 外延 ≝ {g | g ∈ D-Genesis ∧ evolves(g, System)}
# 功能 ⊢ {EvolveSystem, CreateComponents, TransformStructure}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 3.1.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
Constraint: "[!!] PRIMORDIAL_GENESIS"
## 🧬 细胞膜 (Membrane)
### 对外接口 (External Interfaces)
> **How to Interact**: 通过 compile_dna(dna_id, target) 接口对外提供功能域分化能力。
### 对内约束 (Internal Constraints)
> **How to Influence**: 强制要求分化产物必须包含主控器官且物理路径符合 ST01 标准。

---
"""
# 🧬 生命周期编译器 (Life Compiler - LC-03.1)

# 职责: 执行从 DNA (L0) -> 意图 (L1) -> 法则 (L2) -> 器官 (L4) 的全链路物理分化。
# 升级: 引入蓝图模板机制 (Blueprint-aware)

_log = logging.getLogger(__name__)

_VALID_SOURCES = {"evolution", "manual", "federation"}
_VALID_UPDATE_TYPES = {"archetype", "dna_template", "rule"}


@dataclass
class GenomeUpdate:
    """Payload for a genome write-back from the evolution pipeline."""

    source: str  # "evolution" | "manual" | "federation"
    update_type: str  # "archetype" | "dna_template" | "rule"
    content: dict  # The actual update payload
    author: str = ""
    timestamp: float = field(default_factory=time.time)


@dataclass
class UpdateResult:
    """Result of applying a GenomeUpdate."""

    accepted: bool
    genome_version: str = ""
    affected_domains: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


class LifeCompiler(BaseMembrane if BaseMembrane is not object else object):
    def __init__(self, workspace_root, agent_id="@Sage"):
        if BaseMembrane is not object:
            super().__init__(metadata_path="organs/D-Genesis/organs/life_compiler.py")
        self.workspace = Path(workspace_root)
        self.agent_id = agent_id
        # 物理路径定位
        self.spore_dna = self.workspace / "Z-Spore/dna"
        self.spore_templates = self.workspace / "Z-Spore/dna/templates"
        self.l0_rules = self.workspace / "Z-Core/L0-Genome/rules"
        self.l1_rules = self.workspace / "Z-Core/L1-Intent/rules"
        self.l2_rules = self.workspace / "Z-Core/L2-Law/rules"

    def transcribe_genome(self):
        """[Phase 1] 基因转录"""
        _log.info("🧬 [Compiler] 执行基因转录 (Transcription)...")
        self.l0_rules.mkdir(parents=True, exist_ok=True)
        # 仅复制 .md 文件到 rules，忽略目录
        for dna_file in self.spore_dna.glob("*.md"):
            shutil.copy(dna_file, self.l0_rules / dna_file.name)
            _log.info("  └─ 已注入基因片段: {dna_file.name}")

    def express_intent(self):
        """[Phase 2] 意图表达"""
        _log.info("🎯 [Compiler] 执行意图表达 (Expression L0 -> L1)...")
        self.l1_rules.mkdir(parents=True, exist_ok=True)
        target = self.l1_rules / "R1-ACT-SYS-VS01-bootstrap_vision.md"
        if not target.exists():
            content = """---
Type: Vision
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-01_prime_axiom.md
---
# 🌟 原初愿景 (Bootstrap Vision)
核心使命：减小 @Prime 的熵，实现 100% 闭环自治。
驱动公理：R0-ACT-SYS-AX01-01_prime_axiom
"""
            target.write_text(content, encoding="utf-8")
            _log.info("  └─ 已分化愿景: {target.name}")

    def legislate_laws(self):
        """[Phase 3] 法则立法：基于 Blueprint 模板分化 L2 宪法"""
        _log.info("⚖️ [Compiler] 执行法则立法 (Legislation L1 -> L2)...")
        self.l2_rules.mkdir(parents=True, exist_ok=True)

        # 优先使用模板
        if self.spore_templates.exists():
            for tp in self.spore_templates.glob("*.md"):
                new_name = f"R2-ACT-SYS-CT01-{tp.name.replace('_blueprint', '')}"
                shutil.copy(tp, self.l2_rules / new_name)
                _log.info("  └─ 已基于模板分化法典: {new_name}")

        # 兜底生成协议
        laws = ["access_control", "data_integrity"]
        for law in laws:
            target = self.l2_rules / f"R2-ACT-SYS-PT01-{law}_protocol.md"
            if not target.exists():
                target.write_text(f"# Protocol: {law}", encoding="utf-8")

    def differentiate_domain(self, domain_name):
        """[Phase 4] 领域分化"""
        _log.info("🌱 [Compiler] 执行领域分化 (Differentiation -> D-{domain_name})...")
        domain_root = self.workspace / f"D-{domain_name}"
        for sub in ["rules", "organs", "data"]:
            (domain_root / sub).mkdir(parents=True, exist_ok=True)
        self.incubate_organ(domain_name, "main_controller", f"{domain_name} 域的主控器官")

    def incubate_organ(self, domain, organ_name, purpose):
        path = self.workspace / f"D-{domain}/organs/{organ_name}.py"
        code = f"""# Differentiated by LifeCompiler\nclass {organ_name.capitalize()}: pass"""
        path.write_text(code, encoding="utf-8")

    # ─── Write-back API ───────────────────────────────────────────────────

    def accept_genome_update(self, update: GenomeUpdate) -> UpdateResult:
        """Accept a genome update from the evolution pipeline.

        Steps:
        1. Validate update against current genome state
        2. Apply update (merge into existing DNA)
        3. Re-compile affected domains
        4. Return result
        """
        errors = self._validate_update(update)
        if errors:
            return UpdateResult(accepted=False, errors=errors)

        affected: list[str] = []
        try:
            if update.update_type == "dna_template":
                self._apply_dna_template(update.content)
                affected.append("L0-Genome")
            elif update.update_type == "rule":
                affected.extend(self._apply_rule(update.content))
            elif update.update_type == "archetype":
                self._apply_archetype(update.content)
                affected.append("D-Genesis")
        except Exception as exc:  # noqa: BLE001
            _log.error("genome update failed: %s", exc)
            return UpdateResult(accepted=False, errors=[str(exc)])

        self._bump_genome_version(update)
        _log.info(
            "genome update accepted source=%s type=%s domains=%s",
            update.source,
            update.update_type,
            affected,
        )
        return UpdateResult(
            accepted=True,
            genome_version=self.get_genome_version(),
            affected_domains=affected,
        )

    def hot_reload_dna(self, dna_path: str) -> bool:
        """Hot-reload a DNA template without full recompilation.

        Returns True if successful.
        """
        src = Path(dna_path)
        if not src.exists():
            _log.warning("hot_reload_dna: path does not exist: %s", dna_path)
            return False

        try:
            dest = self.spore_templates / src.name
            self.spore_templates.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, dest)
            self._bump_genome_version(
                GenomeUpdate(
                    source="manual", update_type="dna_template", content={"path": dna_path}
                ),
            )
            _log.info("hot_reload_dna: reloaded %s -> %s", src, dest)
            return True
        except Exception as exc:  # noqa: BLE001
            _log.error("hot_reload_dna failed: %s", exc)
            return False

    def get_genome_version(self) -> str:
        """Return current genome version hash."""
        if not hasattr(self, "_genome_version"):
            return self._compute_genome_version()
        return self._genome_version

    # ─── Internal helpers ─────────────────────────────────────────────────

    def _validate_update(self, update: GenomeUpdate) -> list[str]:
        errors: list[str] = []
        if update.source not in _VALID_SOURCES:
            errors.append(f"invalid source: {update.source!r}")
        if update.update_type not in _VALID_UPDATE_TYPES:
            errors.append(f"invalid update_type: {update.update_type!r}")
        if not update.content:
            errors.append("content must be non-empty")
        return errors

    def _apply_dna_template(self, content: dict) -> None:
        name = content.get("name", "unnamed_template")
        body = content.get("body", "")
        self.spore_templates.mkdir(parents=True, exist_ok=True)
        dest = self.spore_templates / f"{name}.md"
        dest.write_text(body, encoding="utf-8")

    def _apply_rule(self, content: dict) -> list[str]:
        layer = content.get("layer", "L0")
        rule_id = content.get("rule_id", "unknown")
        body = content.get("body", "")
        affected: list[str] = []

        layer_map = {"L0": self.l0_rules, "L1": self.l1_rules, "L2": self.l2_rules}
        target_dir = layer_map.get(layer, self.l0_rules)
        target_dir.mkdir(parents=True, exist_ok=True)
        (target_dir / f"{rule_id}.md").write_text(body, encoding="utf-8")
        affected.append(f"{layer}-Genome" if layer == "L0" else layer)
        return affected

    def _apply_archetype(self, content: dict) -> None:
        arch_dir = self.workspace / "D-Genesis/archetypes"
        arch_dir.mkdir(parents=True, exist_ok=True)
        name = content.get("id", "unnamed")
        (arch_dir / f"{name}.json").write_text(
            json.dumps(content, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _bump_genome_version(self, update: GenomeUpdate) -> None:
        prev = getattr(self, "_genome_version", "")
        seed = f"{prev}:{update.source}:{update.update_type}:{update.timestamp}"
        self._genome_version = hashlib.sha256(seed.encode()).hexdigest()[:16]

    def _compute_genome_version(self) -> str:
        parts: list[str] = []
        if self.spore_dna.exists():
            for f in sorted(self.spore_dna.glob("*.md")):
                parts.append(f.name)
        h = hashlib.sha256(":".join(parts).encode()).hexdigest()[:16]
        self._genome_version = h
        return h

    # ─── Genome compilation from axioms ───────────────────────────────────

    def compile_from_axioms(self, axioms: list[dict]) -> dict:
        """Compile a genome specification from base axioms.

        Each axiom is a dict with at least 'type' and 'value' keys.
        Returns a compiled genome dict.
        """
        if not axioms:
            return {"status": "empty", "genome": {}, "errors": ["No axioms provided"]}

        errors = []
        genome = {
            "version": "",
            "axioms_count": len(axioms),
            "layers": {},
            "rules": [],
            "constraints": [],
        }

        for axiom in axioms:
            if not isinstance(axiom, dict):
                errors.append(f"Invalid axiom type: {type(axiom).__name__}")
                continue
            if "type" not in axiom:
                errors.append("Axiom missing 'type' key")
                continue

            atype = axiom["type"]
            if atype == "layer":
                name = axiom.get("name", "unnamed")
                genome["layers"][name] = axiom.get("config", {})
            elif atype == "rule":
                genome["rules"].append(axiom.get("value", ""))
            elif atype == "constraint":
                genome["constraints"].append(axiom.get("value", ""))
            else:
                genome["layers"].setdefault("misc", []).append(axiom)

        genome["version"] = hashlib.sha256(str(axioms).encode()).hexdigest()[:16]

        return {
            "status": "compiled" if not errors else "partial",
            "genome": genome,
            "errors": errors,
        }

    def validate_genome(self, genome: dict) -> tuple[bool, list[str]]:
        """Validate a compiled genome for completeness."""
        errors = []
        if not isinstance(genome, dict):
            return False, ["Genome must be a dict"]
        if "version" not in genome:
            errors.append("Missing 'version'")
        if "layers" not in genome:
            errors.append("Missing 'layers'")
        elif not genome["layers"]:
            errors.append("Genome has no layers defined")
        if "rules" in genome and not isinstance(genome["rules"], list):
            errors.append("'rules' must be a list")
        return len(errors) == 0, errors

    def merge_genomes(self, base: dict, overlay: dict) -> dict:
        """Merge two genome dicts. Overlay values take precedence."""
        merged = {}
        for key in set(list(base.keys()) + list(overlay.keys())):
            base_val = base.get(key)
            overlay_val = overlay.get(key)
            if overlay_val is None:
                merged[key] = base_val
            elif base_val is None:
                merged[key] = overlay_val
            elif isinstance(base_val, dict) and isinstance(overlay_val, dict):
                merged[key] = {**base_val, **overlay_val}
            elif isinstance(base_val, list) and isinstance(overlay_val, list):
                merged[key] = base_val + overlay_val
            else:
                merged[key] = overlay_val
        return merged


def get_compiler(root):
    return LifeCompiler(root)
