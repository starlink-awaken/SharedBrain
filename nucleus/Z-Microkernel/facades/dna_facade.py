from __future__ import annotations

"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: DNA facade for L2 organs to access L0 DNA
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Dna Facade ≡ Module
# 内涵 ≝ {Dna, Facade}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, DnaFacade)}
# 功能 ⊢ {Dna_Facade, Init_Dna, Validate_Facade}
# =============================================================================



import logging
from pathlib import Path
from typing import Any, ClassVar

logger = logging.getLogger(__name__)

class DNAFacade:
    """Facade for DNA access.

    Allows Organs to access Z-Spore DNA without direct imports.
    """
    _instance: ClassVar[DNAFacade | None] = None

    def __new__(cls) -> DNAFacade:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        self._dna_path: Path | None = None

    def get_dna_root(self) -> Path:
        """Get the root directory of DNA axioms."""
        if self._dna_path is None:
            # Calculate path relative to this file
            self._dna_path = Path(__file__).parent.parent.parent / "Z_Spore" / "dna"
        return self._dna_path

    def get_axiom(self, axiom_id: str) -> str:
        """Read a DNA axiom by its ID (filename)."""
        dna_root = self.get_dna_root()
        # Find file matching the ID
        for path in dna_root.glob(f"*{axiom_id}*"):
            if path.is_file():
                return path.read_text(encoding="utf-8")
        raise FileNotFoundError(f"Axiom {axiom_id} not found in {dna_root}")

    def get_gene_package_class(self) -> Any:
        """Get the GenePackage class from Z_Core."""
        from nucleus.Z_Core.L0_Genome.gene_package import GenePackage
        return GenePackage

def get_dna_facade() -> DNAFacade:
    """Get the DNAFacade singleton."""
    return DNAFacade()
