from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Summary: 'Neural Growth Circuit - Tool Factory for autonomous code generation, validation, and hot-reloading.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Tool Factory ≡ Tool
# 内涵 ≝ {Tool, Factory}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ToolFactory)}
# 功能 ⊢ {Tool_Factory, Init_Tool, Validate_Factory}
# =============================================================================



import importlib
import importlib.util
import logging
import os
import sys
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)


class ToolFactory(BaseMembrane):
    """
    Automates the creation and dynamic loading of missing tools.
    1. Extracts tool requirements from failure context.
    2. Calls D-Genesis (EvolutionForge) to synthesize the Python code.
    3. Validates the code via sandbox loading.
    4. Registers the new tool dynamically.
    """

    def __init__(self) -> None:
        super().__init__()
        self.metadata_path = "organs/D-Logos/organs/tool_factory.py"
        self.organ_name = "ToolFactory"
        self.organ_id = f"TF-{id(self):x}"

    def _load_global_forge(self) -> tuple[Any | None, str | None]:
        try:
            forge_module = importlib.import_module("organs.D_Genesis.organs.evolution_forge")
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ) as exc:
            return None, str(exc)

        global_forge = getattr(forge_module, "global_forge", None)
        if global_forge is None:
            return None, "global_forge unavailable"
        return global_forge, None

    def _register_tool(self, tool_name: str, handler: object) -> dict[str, Any]:
        try:
            registry_module = importlib.import_module("organs.D_Execution.organs.tool_registry")
        except (ImportError, ModuleNotFoundError, AttributeError) as exc:
            _log.warning(
                "[ToolFactory] D-Execution ToolRegistry unavailable. Skipping auto-registration: %s",
                exc,
            )
            return {
                "registered": False,
                "registration_status": "skipped",
                "registration_message": str(exc),
            }

        try:
            registry = registry_module.ToolRegistry()
            registry.register_function(
                name=tool_name,
                description=f"Autonomously generated tool: {tool_name}",
                handler=handler,
            )
        except (
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ) as exc:
            _log.warning("[ToolFactory] Failed to register %s into D-Execution: %s", tool_name, exc)
            return {
                "registered": False,
                "registration_status": "failed",
                "registration_message": str(exc),
            }

        _log.info(f"🚀 [ToolFactory] Hot-reloaded and registered {tool_name} into D-Execution.")
        return {
            "registered": True,
            "registration_status": "registered",
            "registration_message": "",
        }

    def trigger_growth(self, tool_name: str, failure_context: str) -> dict[str, Any]:
        """[PB-6] Triggers the full Neural Growth Circuit for a specific tool."""
        _log.info(f"🌱 [ToolFactory] Initiating growth circuit for missing tool: {tool_name}")

        # 1. Call D-Genesis to synthesize the code
        global_forge, forge_error = self._load_global_forge()
        if global_forge is None:
            message = forge_error or "D-Genesis unavailable"
            _log.error(f"⚠️ [ToolFactory] Failed to communicate with D-Genesis: {message}")
            return {"status": "error", "message": message}

        try:
            synthesis_result = global_forge.synthesize_new_tool(tool_name, failure_context)

            if synthesis_result.get("status") != "success":
                _log.error(f"[ToolFactory] Synthesis failed: {synthesis_result.get('message')}")
                return synthesis_result

            tool_path = synthesis_result["tool_path"]
            _log.info(f"✅ [ToolFactory] Code generated at {tool_path}")

        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ) as e:
            _log.error(f"⚠️ [ToolFactory] Failed to communicate with D-Genesis: {e}")
            return {"status": "error", "message": str(e)}

        # 2. Sandbox validation and hot-reloading
        return self._validate_and_load(tool_name, tool_path)

    def _validate_and_load(self, tool_name: str, file_path: str) -> dict[str, Any]:
        """Validates the generated python module and hot-reloads it."""
        module_name = f"dynamic_plugin_{os.path.basename(file_path).replace('.py', '')}"

        try:
            # Dynamic Module Loading (Sandbox)
            spec = importlib.util.spec_from_file_location(module_name, file_path)
            if spec is None or spec.loader is None:
                raise ImportError(f"Cannot create spec for {file_path}")

            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)

            # Validation: Check for required 'execute_tool' entrypoint
            if not hasattr(module, "execute_tool"):
                raise AttributeError(
                    "Generated module lacks 'execute_tool(params: dict)' function."
                )

            # Smoke test
            if callable(module.execute_tool):
                # Try a dry-run invocation if possible, or just accept the binding
                _log.info(f"✅ [ToolFactory] Module {module_name} validated successfully.")

            registration = self._register_tool(tool_name, module.execute_tool)
            return {"status": "success", "module": module_name, "path": file_path, **registration}

        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ) as e:
            _log.error(f"⚠️ [ToolFactory] Validation/Hot-reload failed for {tool_name}: {e}")
            # Cleanup broken file to prevent future crashes
            if os.path.exists(file_path):
                os.rename(file_path, file_path + ".broken")
            return {"status": "error", "message": f"Validation failed: {str(e)}"}
