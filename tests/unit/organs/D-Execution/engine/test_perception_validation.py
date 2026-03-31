# ---
# domain: D-Execution
# layer: test
# status: active
# ---
from __future__ import annotations

import importlib
import time
import pytest

_mod = importlib.import_module("organs.D_Execution.organs.engine.perception_validation")
PerceptionValidation = _mod.PerceptionValidation
PerceptionInput = _mod.PerceptionInput
ValidationResult = _mod.ValidationResult


def _always_valid(inp):
    return []


def _always_invalid(inp):
    return ["bad data"]


def _check_has_key(inp):
    if "key" not in inp.data:
        return ["missing 'key'"]
    return []


class TestPerceptionValidation:
    def _make(self) -> _mod.PerceptionValidation:
        return PerceptionValidation()

    def _input(self, source: str = "sensor_a", data: dict | None = None) -> _mod.PerceptionInput:
        return PerceptionInput(
            input_id="inp1",
            source=source,
            data=data or {},
            timestamp=time.time(),
        )

    def test_validate_no_validator(self):
        pv = self._make()
        result = pv.validate(self._input("unknown"))
        assert result.valid is False
        assert any("No validator" in i for i in result.issues)

    def test_validate_passes(self):
        pv = self._make()
        pv.register_validator("sensor_a", _always_valid)
        result = pv.validate(self._input("sensor_a"))
        assert result.valid is True
        assert result.issues == []

    def test_validate_fails(self):
        pv = self._make()
        pv.register_validator("sensor_a", _always_invalid)
        result = pv.validate(self._input("sensor_a"))
        assert result.valid is False
        assert "bad data" in result.issues

    def test_validate_batch(self):
        pv = self._make()
        pv.register_validator("sensor_a", _always_valid)
        inputs = [self._input("sensor_a") for _ in range(3)]
        results = pv.validate_batch(inputs)
        assert len(results) == 3
        assert all(r.valid for r in results)

    def test_trusted_sources(self):
        pv = self._make()
        pv.register_validator("good", _always_valid)
        pv.register_validator("bad", _always_invalid)
        for _ in range(10):
            pv.validate(self._input("good"))
            pv.validate(self._input("bad"))
        trusted = pv.get_trusted_sources()
        assert "good" in trusted
        assert "bad" not in trusted

    def test_source_stats(self):
        pv = self._make()
        pv.register_validator("s", _always_valid)
        pv.validate(self._input("s"))
        pv.validate(self._input("s"))
        stats = pv.get_source_stats("s")
        assert stats["passed"] == 2
        assert stats["failed"] == 0
        assert stats["pass_rate"] == 1.0

    def test_adjust_confidence(self):
        pv = self._make()
        pv.register_validator("s", _always_valid)
        pv.validate(self._input("s"))
        inp = self._input("s")
        inp.confidence = 0.8
        adj = pv.adjust_confidence(inp)
        assert 0.0 < adj <= 0.8

    def test_rejection_reasons(self):
        pv = self._make()
        pv.register_validator("s", _always_invalid)
        pv.validate(self._input("s"))
        pv.validate(self._input("s"))
        reasons = pv.get_rejection_reasons()
        assert reasons.get("bad data", 0) == 2

    def test_custom_validator(self):
        pv = self._make()
        pv.register_validator("s", _check_has_key)
        r1 = pv.validate(self._input("s", data={}))
        assert r1.valid is False
        r2 = pv.validate(self._input("s", data={"key": "val"}))
        assert r2.valid is True

    def test_validator_exception(self):
        def broken(inp):
            raise RuntimeError("boom")
        pv = self._make()
        pv.register_validator("s", broken)
        result = pv.validate(self._input("s"))
        assert result.valid is False
        assert any("boom" in i for i in result.issues)
