"""Backward-compatible re-export — canonical source is nucleus.governance.committee."""
from __future__ import annotations

from nucleus.governance.committee import (  # noqa: F401
    Committee,
    CommitteeCharter,
    CommitteeFactory,
    CommitteeRole,
    DecisionAuthority,
    DeliberationItem,
    DeliberationResult,
    RoleType,
    make_advisory_committee,
    make_execution_committee,
    make_product_committee,
)

__all__ = [
    "Committee",
    "CommitteeCharter",
    "CommitteeFactory",
    "CommitteeRole",
    "DecisionAuthority",
    "DeliberationItem",
    "DeliberationResult",
    "RoleType",
    "make_advisory_committee",
    "make_execution_committee",
    "make_product_committee",
]
