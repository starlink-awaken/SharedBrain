from typing import Dict, Any, Optional
from L3_Reasoning import ReasoningEngine
from L4_Context import ContextPipeline, timestamp_processor, user_intent_processor
from adapters.sensor_adapter import SensorAdapter


class HybridCortex:
    def __init__(self, root_dir: str = None):
        self.engine = ReasoningEngine(root_dir)
        self.context_pipeline = ContextPipeline()
        self.sensor_adapter = SensorAdapter()

        self.context_pipeline.add_processor(timestamp_processor)
        self.context_pipeline.add_processor(user_intent_processor)

    def process(self, query: str, context: Dict[str, Any] = None, mode: str = "auto") -> str:
        if query.startswith("/scan ") or query.startswith("/research "):
            target = query.split(" ", 1)[1]
            return self.sensor_adapter.acquire_knowledge(target)

        if query.startswith("/read "):
            target = query.split(" ", 1)[1]
            return self.sensor_adapter.acquire_knowledge(target, sensor_type="document")

        enriched_context = self.context_pipeline.process(query, context or {})

        if mode == "auto":
            complexity = enriched_context.get("complexity", "low")
            mode = "analysis" if complexity == "high" else "intuition"

        response = self.engine.think(query, enriched_context, mode)

        return response
