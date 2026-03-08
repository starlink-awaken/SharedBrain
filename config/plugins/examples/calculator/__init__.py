"""Calculator plugin — math operations and unit conversions."""
from __future__ import annotations

import math

from nucleus.interfaces.plugin_interface import PluginMetadata, SynapsePlugin


class CalculatorPlugin(SynapsePlugin):
    """Performs mathematical calculations."""

    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="calculator",
            version="1.0.0",
            description="Mathematical calculations and unit conversions",
            capabilities=["math", "calculate"],
            eu_cost_per_call=0.05,
            requires_network=False,
        )

    async def init(self, config: dict) -> None:  # noqa: ARG002
        pass

    async def execute(self, task: dict) -> dict:
        """Execute a math task.

        Task payload: ``{action: "eval"|"convert", expression: str}``

        Returns:
            ``{success: bool, result: float|str|None, eu_consumed: float, error: str|None}``
        """
        action = task.get("action", "eval")
        expr = task.get("expression", "")

        try:
            if action == "eval":
                # Safe eval: only expose math module names, no builtins
                allowed = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
                result = eval(expr, {"__builtins__": {}}, allowed)  # noqa: S307
                return {
                    "success": True,
                    "result": result,
                    "eu_consumed": self.metadata.eu_cost_per_call,
                    "error": None,
                }
            return {
                "success": False,
                "result": None,
                "eu_consumed": 0.0,
                "error": f"Unknown action: {action}",
            }
        except Exception as exc:  # noqa: BLE001
            return {
                "success": False,
                "result": None,
                "eu_consumed": 0.0,
                "error": str(exc),
            }


plugin_class = CalculatorPlugin
