"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""
from __future__ import annotations

import sys
import types

import pytest

from organs.D_Genesis.organs.ego_engine import EgoEngine


def _register_module(monkeypatch: pytest.MonkeyPatch, name: str, **attrs: object) -> types.ModuleType:
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    monkeypatch.setitem(sys.modules, name, module)
    return module


class TestEgoEngineExceptionBoundaries:
    @pytest.mark.asyncio
    async def test_sense_state_propagates_unexpected_ledger_error(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        engine = EgoEngine()

        class RouterStub:
            pass

        def _broken_get_ledger():
            raise RuntimeError("ledger exploded")

        _register_module(
            monkeypatch,
            "nucleus.Z_Microkernel.organs.uri_router",
            Router=RouterStub,
        )
        _register_module(
            monkeypatch,
            "organs.D_Economy.organs.energy_ledger",
            get_ledger=_broken_get_ledger,
        )

        with pytest.raises(RuntimeError, match="ledger exploded"):
            await engine._sense_state()

    @pytest.mark.asyncio
    async def test_spark_propagates_unexpected_router_error(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        engine = EgoEngine()

        class BrokenRouter:
            @staticmethod
            async def call(*_args, **_kwargs):
                raise RuntimeError("spawn exploded")

        _register_module(
            monkeypatch,
            "nucleus.Z_Microkernel.organs.uri_router",
            Router=BrokenRouter,
        )
        monkeypatch.setattr(engine, "_generate_intent", lambda _motivation: "repair the kernel")

        with pytest.raises(RuntimeError, match="spawn exploded"):
            await engine.spark(force=True, injected_state={"eu_balance": 1.0, "failed_tasks_count": 0})
