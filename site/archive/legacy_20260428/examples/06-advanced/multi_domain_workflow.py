#!/usr/bin/env python3
"""
Multi-Domain Workflow Example

Demonstrates orchestrating work across multiple domains.
"""

import asyncio
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from nucleus.Z_Microkernel.constants import LoggingConfig
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = LoggingConfig.setup_logging("multi_domain_workflow")
WORKFLOW_RUNTIME_ERRORS = (AttributeError, OSError, RuntimeError, TypeError, ValueError)


@dataclass
class WorkflowStep:
    """A single step in a workflow."""
    name: str
    domain: str
    action: str
    params: dict[str, Any]
    depends_on: list[str] | None = None


class WorkflowOrchestrator(BaseMembrane):
    """Orchestrates multi-domain workflows."""

    async def on_birth(self, config: dict | None = None) -> None:
        self.workflows: dict[str, list[WorkflowStep]] = {}

    async def define_workflow(self, name: str, steps: list[WorkflowStep]) -> None:
        """Define a new workflow."""
        self.workflows[name] = steps
        _log.info(f"Defined workflow '{name}' with {len(steps)} steps")

    async def execute_workflow(self, workflow_name: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
        """Execute a defined workflow."""
        if workflow_name not in self.workflows:
            raise ValueError(f"Workflow '{workflow_name}' not found")

        steps = self.workflows[workflow_name]
        results = {}
        context = context or {}

        _log.info(f"Executing workflow '{workflow_name}'")

        for step in steps:
            # Check dependencies
            if step.depends_on:
                for dep in step.depends_on:
                    if dep not in results:
                        raise RuntimeError(f"Dependency '{dep}' not satisfied for step '{step.name}'")

            # Execute step
            _log.info(f"Executing step: {step.name} ({step.domain})")

            try:
                result = await self._execute_step(step, context)
                results[step.name] = {
                    "status": "success",
                    "result": result
                }
                _log.info(f"Step '{step.name}' completed successfully")

            except WORKFLOW_RUNTIME_ERRORS as e:
                results[step.name] = {
                    "status": "failed",
                    "error": str(e)
                }
                _log.error(f"Step '{step.name}' failed: {e}")

                # Decide whether to continue or abort
                if step.params.get("abort_on_failure", True):
                    _log.warning(f"Aborting workflow '{workflow_name}' due to step failure")
                    break

        return {
            "workflow": workflow_name,
            "steps_executed": len(results),
            "results": results,
            "success": all(r["status"] == "success" for r in results.values())
        }

    async def _execute_step(self, step: WorkflowStep, context: dict[str, Any]) -> Any:
        """Execute a single workflow step."""
        uri = f"bos://{step.domain}/{step.action}"
        params = {**step.params, "context": context}

        result = await self.call_uri(uri, params)

        if not result.get("success"):
            raise RuntimeError(result.get("error", "Unknown error"))

        return result.get("data")


async def demonstrate_workflow() -> None:
    """Demonstrate multi-domain workflow."""
    print("\n🔄 Multi-Domain Workflow Example\n")

    orchestrator = WorkflowOrchestrator()
    await orchestrator.on_birth()

    # Define a content processing workflow
    workflow_steps = [
        WorkflowStep(
            name="fetch_content",
            domain="D-Harvest",
            action="content/fetch",
            params={"url": "https://example.com/article"}
        ),
        WorkflowStep(
            name="extract_knowledge",
            domain="D-Knowledge",
            action="docs/docs/knowledge/extract",
            params={"method": "semantic"},
            depends_on=["fetch_content"]
        ),
        WorkflowStep(
            name="store_in_memory",
            domain="D-Memory",
            action="store",
            params={"index": True},
            depends_on=["extract_knowledge"]
        ),
        WorkflowStep(
            name="create_embedding",
            domain="D-Memory",
            action="embedding/create",
            params={"model": "text-embedding-3-small"},
            depends_on=["store_in_memory"]
        ),
        WorkflowStep(
            name="log_processing",
            domain="D-Monitoring",
            action="event/log",
            params={"level": "info"},
            depends_on=["create_embedding"],
        )
    ]

    # Define the workflow
    await orchestrator.define_workflow("content_processing", workflow_steps)

    # Execute the workflow (simulated)
    print("Workflow: Content Processing")
    print("Steps:")
    for i, step in enumerate(workflow_steps, 1):
        deps = f" (depends on: {', '.join(step.depends_on)})" if step.depends_on else ""
        print(f"  {i}. {step.name} → {step.domain}{deps}")

    print("\nNote: This example shows the workflow pattern.")
    print("Actual execution requires running B-OS services.")

    print("\n✅ Workflow pattern demonstrated!")


if __name__ == "__main__":
    asyncio.run(demonstrate_workflow())
    sys.exit(0)
