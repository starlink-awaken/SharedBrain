"""
---
Type: Tests
Status: ACTIVE
Layer: L3
Summary: 'Unit tests for NectarMarket dynamic weight adjustment.'
---
"""

from __future__ import annotations

import importlib.util
from importlib import import_module
from pathlib import Path

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from organs.D_Economy.organs.nectar_market import NectarMarket

# ── Helpers ───────────────────────────────────────────────────────────────────


def _approx_sum(weights: tuple[float, float, float, float]) -> float:
    return sum(weights)


# ── Default state ─────────────────────────────────────────────────────────────


def test_default_base_weights_sum_to_one():
    m = NectarMarket()
    assert abs(_approx_sum(m.base_weights) - 1.0) < 1e-9


def test_default_base_weights_values():
    m = NectarMarket()
    assert m.base_weights == (0.30, 0.25, 0.30, 0.15)


def test_default_scale():
    m = NectarMarket()
    assert m.scale == 100.0


def test_default_domain_weights_empty():
    m = NectarMarket()
    assert m.domain_weights == {}


# ── scarcity_factor ───────────────────────────────────────────────────────────


def test_scarcity_factor_unknown_domain_returns_one():
    m = NectarMarket()
    assert m.scarcity_factor("unknown_domain") == 1.0


def test_scarcity_factor_known_domain():
    m = NectarMarket(domain_weights={"search": 1.5})
    assert m.scarcity_factor("search") == 1.5


def test_scarcity_factor_empty_string_domain():
    m = NectarMarket()
    assert m.scarcity_factor("") == 1.0


# ── set_domain_weight ─────────────────────────────────────────────────────────


def test_set_domain_weight_persists():
    m = NectarMarket()
    m.set_domain_weight("coding", 2.0)
    assert m.domain_weights["coding"] == 2.0


def test_set_domain_weight_overwrite():
    m = NectarMarket(domain_weights={"coding": 1.0})
    m.set_domain_weight("coding", 0.5)
    assert m.domain_weights["coding"] == 0.5


def test_set_domain_weight_reflected_in_scarcity_factor():
    m = NectarMarket()
    m.set_domain_weight("infra", 1.8)
    assert m.scarcity_factor("infra") == 1.8


# ── adjust_weights ────────────────────────────────────────────────────────────


def test_adjust_weights_neutral_utilization_sums_to_one():
    m = NectarMarket()
    w = m.adjust_weights(domain="", utilization=0.5)
    assert abs(sum(w) - 1.0) < 1e-9


def test_adjust_weights_high_utilization_boosts_w3():
    """W3 (index 2) should be higher under high utilization than at baseline."""
    m = NectarMarket()
    w_base = m.adjust_weights(domain="", utilization=0.5)
    w_high = m.adjust_weights(domain="", utilization=1.0)
    assert w_high[2] > w_base[2]


def test_adjust_weights_low_utilization_boosts_w1():
    """W1 (index 0) should be higher under low utilization than at baseline."""
    m = NectarMarket()
    w_base = m.adjust_weights(domain="", utilization=0.5)
    w_low = m.adjust_weights(domain="", utilization=0.0)
    assert w_low[0] > w_base[0]


def test_adjust_weights_high_utilization_sums_to_one():
    m = NectarMarket()
    w = m.adjust_weights(domain="", utilization=0.95)
    assert abs(sum(w) - 1.0) < 1e-9


def test_adjust_weights_low_utilization_sums_to_one():
    m = NectarMarket()
    w = m.adjust_weights(domain="", utilization=0.05)
    assert abs(sum(w) - 1.0) < 1e-9


def test_adjust_weights_boundary_08_sums_to_one():
    m = NectarMarket()
    w = m.adjust_weights(domain="", utilization=0.8)
    assert abs(sum(w) - 1.0) < 1e-9


def test_adjust_weights_boundary_02_sums_to_one():
    m = NectarMarket()
    w = m.adjust_weights(domain="", utilization=0.2)
    assert abs(sum(w) - 1.0) < 1e-9


def test_adjust_weights_returns_four_floats():
    m = NectarMarket()
    w = m.adjust_weights(domain="", utilization=0.5)
    assert len(w) == 4
    assert all(isinstance(x, float) for x in w)


# ── to_dict ───────────────────────────────────────────────────────────────────


def test_to_dict_has_required_keys():
    m = NectarMarket()
    d = m.to_dict()
    assert "domain_weights" in d
    assert "base_weights" in d
    assert "scale" in d


def test_to_dict_domain_weights_matches():
    m = NectarMarket(domain_weights={"ops": 1.2})
    d = m.to_dict()
    assert d["domain_weights"] == {"ops": 1.2}


def test_to_dict_base_weights_is_list():
    m = NectarMarket()
    d = m.to_dict()
    assert isinstance(d["base_weights"], list)
    assert len(d["base_weights"]) == 4


def test_to_dict_scale_correct():
    m = NectarMarket(scale=200.0)
    d = m.to_dict()
    assert d["scale"] == 200.0
