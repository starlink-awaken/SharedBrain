from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Constraint: "[!!] PHENOTYPE_ENGINE"
Summary: 'PhenotypeEngine — maps genotype (genome) to phenotype (observable traits).'
Tags:
- genesis
- phenotype
- expression
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Phenotype Engine ≡ Engine
# 内涵 ≝ {Phenotype, Engine}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, PhenotypeEngine)}
# 功能 ⊢ {Phenotype_Engine, Init_Phenotype, Validate_Engine}
# =============================================================================



import hashlib
import logging
import threading
import time
from dataclasses import dataclass, field
from typing import Any

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass
class Gene:
    """Single gene in a genome."""

    gene_id: str
    name: str
    value: Any
    expression_level: float = 1.0  # 0-1 how strongly expressed
    conditions: dict = field(default_factory=dict)  # env conditions for expression


@dataclass
class Phenotype:
    """Observable traits expressed from a genome."""

    phenotype_id: str
    traits: dict[str, Any]  # trait_name → expressed_value
    source_genes: list[str]  # gene_ids that contributed
    environment: dict  # environment at expression time
    fitness: float = 0.0  # 0-1 how well adapted
    timestamp: float = field(default_factory=time.time)


@dataclass
class ExpressionProfile:
    """Summary snapshot of the current expression state."""

    profile_id: str
    genome_version: str
    expressed_genes: int
    suppressed_genes: int
    trait_count: int
    dominant_traits: list[str]
    fitness_score: float


# ---------------------------------------------------------------------------
# PhenotypeEngine
# ---------------------------------------------------------------------------


class PhenotypeEngine:
    """Maps genotype (genome) to phenotype (observable traits).

    Process:
    1. Load genome (dict of genes)
    2. Apply environment modifiers (boost/suppress gene expression)
    3. Express genes above threshold into phenotype traits
    4. Evaluate fitness of resulting phenotype
    """

    EXPRESSION_THRESHOLD = 0.3  # Genes below this are suppressed

    def __init__(self, config: dict | None = None) -> None:
        self._config: dict = config or {}
        self._genome: dict[str, Gene] = {}
        self._environment: dict = {}
        self._last_phenotype: Phenotype | None = None
        self._lock = threading.Lock()

    # -- genome loading -----------------------------------------------------

    def load_genome(self, genome: dict[str, Gene]) -> None:
        """Replace the current genome with *genome*."""
        with self._lock:
            self._genome = dict(genome)
            self._last_phenotype = None
            _log.info("Loaded genome with %d genes", len(self._genome))

    def get_genome(self) -> dict[str, Gene]:
        """Return a shallow copy of the current genome."""
        with self._lock:
            return dict(self._genome)

    # -- environment --------------------------------------------------------

    def set_environment(self, env: dict) -> None:
        """Set the environment context used during expression."""
        with self._lock:
            self._environment = dict(env)

    def apply_modifier(self, gene_id: str, modifier: float) -> float:
        """Apply an environment modifier to a gene's expression level.

        The new level is clamped to [0, 1].
        Returns the resulting expression level.
        Raises ``KeyError`` if gene_id is not in the genome.
        """
        with self._lock:
            gene = self._genome[gene_id]  # may raise KeyError
            new_level = max(0.0, min(1.0, gene.expression_level * modifier))
            gene.expression_level = new_level
            return new_level

    # -- expression ---------------------------------------------------------

    def express(self, environment: dict | None = None) -> Phenotype:
        """Express the genome into a phenotype given an environment.

        If *environment* is provided it is merged on top of the stored
        environment for this expression cycle only.
        """
        with self._lock:
            env = dict(self._environment)
            if environment:
                env.update(environment)

            traits: dict[str, Any] = {}
            source_genes: list[str] = []

            for gene in self._genome.values():
                effective_level = self._effective_expression(gene, env)
                if effective_level >= self.EXPRESSION_THRESHOLD:
                    traits[gene.name] = gene.value
                    source_genes.append(gene.gene_id)

            pid = hashlib.sha256(f"{sorted(traits.keys())}:{time.time()}".encode()).hexdigest()[:12]

            phenotype = Phenotype(
                phenotype_id=pid,
                traits=traits,
                source_genes=source_genes,
                environment=env,
            )
            self._last_phenotype = phenotype
            _log.info(
                "Expressed %d traits from %d genes",
                len(traits),
                len(self._genome),
            )
            return phenotype

    def get_expression_profile(self) -> ExpressionProfile:
        """Return a summary of the latest expression state."""
        with self._lock:
            expressed = 0
            suppressed = 0
            for gene in self._genome.values():
                level = self._effective_expression(gene, self._environment)
                if level >= self.EXPRESSION_THRESHOLD:
                    expressed += 1
                else:
                    suppressed += 1

            dominant = self._dominant_traits_unlocked(5)
            fitness = self._last_phenotype.fitness if self._last_phenotype else 0.0
            genome_hash = hashlib.sha256(str(sorted(self._genome.keys())).encode()).hexdigest()[:8]

            return ExpressionProfile(
                profile_id=f"profile-{genome_hash}",
                genome_version=genome_hash,
                expressed_genes=expressed,
                suppressed_genes=suppressed,
                trait_count=len(self._last_phenotype.traits) if self._last_phenotype else expressed,
                dominant_traits=dominant,
                fitness_score=fitness,
            )

    # -- fitness evaluation -------------------------------------------------

    def evaluate_fitness(self, phenotype: Phenotype, criteria: dict | None = None) -> float:
        """Score phenotype fitness against *criteria*.

        *criteria* maps trait names to target values.  A trait that matches
        its target exactly scores 1.0; numeric traits score proportionally.
        The overall fitness is the mean of individual trait scores.
        """
        if not criteria:
            score = len(phenotype.traits) / max(len(self._genome), 1)
            phenotype.fitness = min(1.0, score)
            return phenotype.fitness

        scores: list[float] = []
        for trait_name, target in criteria.items():
            actual = phenotype.traits.get(trait_name)
            if actual is None:
                scores.append(0.0)
            elif actual == target:
                scores.append(1.0)
            elif isinstance(actual, (int, float)) and isinstance(target, (int, float)):
                if target != 0:
                    scores.append(max(0.0, 1.0 - abs(actual - target) / abs(target)))
                else:
                    scores.append(1.0 if actual == 0 else 0.0)
            else:
                scores.append(0.0)

        fitness = sum(scores) / len(scores) if scores else 0.0
        phenotype.fitness = fitness
        return fitness

    # -- analysis -----------------------------------------------------------

    def compare_phenotypes(self, a: Phenotype, b: Phenotype) -> dict:
        """Compare two phenotypes.

        Returns dict with keys: shared_traits, only_a, only_b, fitness_delta.
        """
        a_keys = set(a.traits.keys())
        b_keys = set(b.traits.keys())
        shared = a_keys & b_keys
        return {
            "shared_traits": {k: (a.traits[k], b.traits[k]) for k in shared},
            "only_a": {k: a.traits[k] for k in a_keys - b_keys},
            "only_b": {k: b.traits[k] for k in b_keys - a_keys},
            "fitness_delta": b.fitness - a.fitness,
        }

    def predict_expression(self, gene_id: str, environment: dict) -> float:
        """Predict expression level for *gene_id* in a hypothetical environment.

        Raises ``KeyError`` if gene_id is not in the genome.
        """
        with self._lock:
            gene = self._genome[gene_id]
            return self._effective_expression(gene, environment)

    def get_dominant_traits(self, n: int = 5) -> list[str]:
        """Return the top-*n* dominant trait names from the current genome."""
        with self._lock:
            return self._dominant_traits_unlocked(n)

    def get_suppressed_genes(self) -> list[str]:
        """Return gene_ids whose effective expression is below threshold."""
        with self._lock:
            return [
                g.gene_id
                for g in self._genome.values()
                if self._effective_expression(g, self._environment) < self.EXPRESSION_THRESHOLD
            ]

    # -- internal helpers ---------------------------------------------------

    def _effective_expression(self, gene: Gene, env: dict) -> float:
        """Compute effective expression considering environment conditions."""
        level = gene.expression_level
        for cond_key, cond_val in gene.conditions.items():
            env_val = env.get(cond_key)
            if env_val is None:
                level *= 0.5  # missing condition dampens expression
            elif env_val == cond_val:
                level *= 1.2  # matching condition boosts
            else:
                level *= 0.7  # mismatching condition reduces
        return max(0.0, min(1.0, level))

    def _dominant_traits_unlocked(self, n: int) -> list[str]:
        """Return top-n genes by effective expression (caller holds lock)."""
        ranked = sorted(
            self._genome.values(),
            key=lambda g: self._effective_expression(g, self._environment),
            reverse=True,
        )
        return [
            g.name
            for g in ranked[:n]
            if self._effective_expression(g, self._environment) >= self.EXPRESSION_THRESHOLD
        ]
