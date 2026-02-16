from typing import Dict, Any, List
from .synapse_processor import synapse_processor


class ContextPipeline:
    def __init__(self):
        self.context_processors = [timestamp_processor, user_intent_processor, synapse_processor]

    def add_processor(self, processor):
        self.context_processors.append(processor)

    def process(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        print(f"[ContextPipeline] Processing context for: {query}")

        enriched_context = context.copy()
        enriched_context["query"] = query

        for processor in self.context_processors:
            enriched_context = processor(enriched_context)

        return enriched_context


def timestamp_processor(context: Dict[str, Any]) -> Dict[str, Any]:
    import datetime

    context["timestamp"] = datetime.datetime.now().isoformat()
    return context


def user_intent_processor(context: Dict[str, Any]) -> Dict[str, Any]:
    query = context.get("query", "").lower()
    if "why" in query or "how" in query:
        context["intent"] = "explanation"
        context["complexity"] = "high"
    else:
        context["intent"] = "fact"
        context["complexity"] = "low"
    return context
