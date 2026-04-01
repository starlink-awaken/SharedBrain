# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.intent_classifier import (  # noqa: F401
    ClassificationResult,
    ComplexityLevel,
    IntentClassifier,
)

