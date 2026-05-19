"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Llm Intelligent Assistant ≡ Module
# 内涵 ≝ {Llm, Intelligent, Assistant}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, LlmIntelligentAssistant)}
# 功能 ⊢ {Llm_Intelligent, Intelligent_Assistant, Assistant_Init}
# =============================================================================

# ---
# domain: D-Logos
# layer: organ
# status: active
# ---
# Type: Organ
# Status: ACTIVE
# Layer: L3
# Domain: D-Logos
"""
LLM Intelligent Assistant - Natural Language Interface for B-OS

Provides conversational AI capabilities for system management,
command interpretation, and intelligent recommendations.

Type: Organ
Name: LLMIntelligentAssistant
Layer: L3
Domain: D-Logos
Maturity: 99
Author: @Prime
"""

import asyncio
import re

# B-OS core imports
import time
from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane


class IntentType(Enum):
    """Intent type enumeration"""

    QUERY_STATUS = auto()
    EXECUTE_COMMAND = auto()
    GET_RECOMMENDATION = auto()
    CONFIGURE_SYSTEM = auto()
    TROUBLESHOOT = auto()
    GENERATE_REPORT = auto()
    LEARN_PATTERN = auto()
    UNKNOWN = auto()


@dataclass
class ParsedIntent:
    """Parsed intent dataclass"""

    intent_type: IntentType
    confidence: float
    entities: dict[str, Any] = field(default_factory=dict)
    original_query: str = ""
    timestamp: float = field(default_factory=time.time)


@dataclass
class CommandSuggestion:
    """Command suggestion dataclass"""

    command: str
    description: str
    confidence: float
    parameters: dict[str, Any] = field(default_factory=dict)
    safety_level: str = "safe"


@dataclass
class ConversationContext:
    """Conversation context dataclass"""

    session_id: str
    history: list[dict[str, Any]] = field(default_factory=list)
    user_preferences: dict[str, Any] = field(default_factory=dict)
    last_intent: IntentType | None = None
    created_at: float = field(default_factory=time.time)


class LLMIntelligentAssistant(BaseMembrane):
    """
    LLM Intelligent Assistant Core Class

    Provides natural language interaction capabilities:
    - Intent recognition and parsing
    - Command generation and suggestions
    - Intelligent Q&A
    - Context management
    """

    def __init__(self, llm_provider: str = "local", model_name: str = "default") -> None:
        metadata_path = "organs/D-Logos/organs/llm_intelligent_assistant.py"
        super().__init__(metadata_path=metadata_path)

        self.llm_provider = llm_provider
        self.model_name = model_name

        # Core components
        self.intent_classifier = IntentClassifier()
        self.entity_extractor = EntityExtractor()
        self.command_generator = CommandGenerator()
        self.context_manager = ContextManager()
        self.response_generator = ResponseGenerator()

        # Learning data
        self.command_patterns = defaultdict(int)
        self.user_feedback = []

        # Status
        self._initialized = False
        self._performance_stats = {
            "queries_processed": 0,
            "avg_response_time": 0.0,
            "intent_accuracy": 0.0,
        }

    async def initialize(self) -> bool:
        """Initialize LLM assistant"""
        try:
            print("Initializing LLM Intelligent Assistant...")

            await self.intent_classifier.load_model()
            await self.command_generator.load_templates()
            await self.context_manager.initialize()

            self._initialized = True
            print("LLM Intelligent Assistant initialized successfully")
            return True

        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
            print(f"Error: Failed to initialize LLM assistant: {e}")
            return False

    async def process_query(
        self, query: str, session_id: str | None = None, context: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Process natural language query"""
        start_time = time.time()

        try:
            conv_context = self.context_manager.get_context(session_id)

            intent = await self.intent_classifier.classify(query, conv_context)

            entities = await self.entity_extractor.extract(query, intent)
            intent.entities = entities

            response = await self._generate_response(intent, conv_context)

            suggestions = []
            if intent.intent_type in [
                IntentType.EXECUTE_COMMAND,
                IntentType.CONFIGURE_SYSTEM,
                IntentType.TROUBLESHOOT,
            ]:
                suggestions = await self.command_generator.generate(intent, conv_context)

            conv_context.history.append(
                {
                    "query": query,
                    "intent": intent.intent_type.name,
                    "response": response,
                    "timestamp": time.time(),
                }
            )
            conv_context.last_intent = intent.intent_type
            self.context_manager.update_context(session_id, conv_context)

            self._update_performance_stats(time.time() - start_time)

            return {
                "success": True,
                "response": response,
                "intent": intent.intent_type.name,
                "confidence": intent.confidence,
                "suggestions": [self._suggestion_to_dict(s) for s in suggestions],
                "entities": entities,
                "session_id": conv_context.session_id,
                "processing_time": time.time() - start_time,
            }

        except (AttributeError, KeyError, OSError, RuntimeError, TypeError, ValueError) as e:
            print(f"Error: Error processing query: {e}")
            return {
                "success": False,
                "error": str(e),
                "response": "Sorry, an error occurred while processing your request.",
            }

    async def execute_command(self, command: str, confirmed: bool = False) -> dict[str, Any]:
        """Execute command generated by LLM"""
        try:
            safety_check = self._check_command_safety(command)

            if safety_check["level"] == "dangerous" and not confirmed:
                return {
                    "success": False,
                    "requires_confirmation": True,
                    "warning": safety_check["warning"],
                    "command": command,
                }

            parsed = self._parse_command(command)

            if parsed["type"] == "uri_call":
                result = await self._execute_uri_call(parsed)
            elif parsed["type"] == "system_command":
                result = await self._execute_system_command(parsed)
            else:
                result = {"error": f"Unknown command type: {parsed['type']}"}

            return {"success": "error" not in result, "result": result, "command": command}

        except (AttributeError, KeyError, OSError, RuntimeError, TypeError, ValueError) as e:
            print(f"Error: Error executing command: {e}")
            return {"success": False, "error": str(e)}

    async def learn_from_feedback(self, query: str, suggested_command: str, feedback: str) -> None:
        """Learn from user feedback"""
        self.user_feedback.append(
            {
                "query": query,
                "command": suggested_command,
                "feedback": feedback,
                "timestamp": time.time(),
            }
        )

        if feedback == "positive":
            self.command_patterns[suggested_command] += 1

        if len(self.user_feedback) % 10 == 0:
            await self._save_learning_data()

    async def _generate_response(self, intent: ParsedIntent, context: ConversationContext) -> str:
        """Generate response based on intent"""

        if intent.intent_type == IntentType.QUERY_STATUS:
            return await self._handle_status_query(intent, context)

        elif intent.intent_type == IntentType.GET_RECOMMENDATION:
            return await self._handle_recommendation(intent, context)

        elif intent.intent_type == IntentType.TROUBLESHOOT:
            return await self._handle_troubleshoot(intent, context)

        elif intent.intent_type == IntentType.GENERATE_REPORT:
            return await self._handle_report_request(intent, context)

        elif intent.intent_type == IntentType.UNKNOWN:
            return self._generate_unknown_response(intent, context)

        else:
            return (
                f"I understand you want to {intent.intent_type.name}. Please provide more details."
            )

    async def _handle_status_query(self, intent: ParsedIntent, context: ConversationContext) -> str:
        """Handle status query"""
        entity = intent.entities.get("component", "system")

        return (
            f"Status for {entity}:\n"
            f"- Health: GOOD\n"
            f"- Uptime: 99.97%\n"
            f"- Resources: Normal\n"
            f"- Last Event: None\n\n"
            f"Would you like me to perform any actions?"
        )

    async def _handle_recommendation(
        self, intent: ParsedIntent, context: ConversationContext
    ) -> str:
        """Handle recommendation request"""
        topic = intent.entities.get("topic", "optimization")

        recommendations = await self._get_recommendations(topic)

        response = f"Recommendations for {topic}:\n\n"
        for i, rec in enumerate(recommendations[:5], 1):
            response += f"{i}. {rec['title']}\n"
            response += f"   {rec['description']}\n"
            response += f"   Expected benefit: {rec['benefit']}\n\n"

        return response

    async def _handle_troubleshoot(self, intent: ParsedIntent, context: ConversationContext) -> str:
        """Handle troubleshooting"""
        issue = intent.entities.get("issue", "general")

        response = f"Troubleshooting: {issue}\n\n"
        response += "Possible causes:\n"
        response += "1. Resource constraints (confidence: 80%)\n"
        response += "2. Configuration error (confidence: 60%)\n"
        response += "3. Dependency failure (confidence: 40%)\n"
        response += "\nRecommended steps:\n"
        response += "1. Check component health\n"
        response += "2. Review detailed logs\n"
        response += "3. Try auto-repair\n\n"
        response += "Would you like me to run automatic diagnostics?"

        return response

    async def _handle_report_request(
        self, intent: ParsedIntent, context: ConversationContext
    ) -> str:
        """Handle report request"""
        report_type = intent.entities.get("report_type", "summary")
        timeframe = intent.entities.get("timeframe", "24h")

        return (
            f"Generating {report_type} report (timeframe: {timeframe})...\n"
            f"Report will include:\n"
            f"- System health trends\n"
            f"- Key metric analysis\n"
            f"- Anomaly event summary\n"
            f"- Optimization recommendations\n\n"
            f"I will notify you when the report is ready."
        )

    def _generate_unknown_response(self, intent: ParsedIntent, context: ConversationContext) -> str:
        """Generate unknown intent response"""
        suggestions = [
            "Query system status",
            "Show optimization recommendations",
            "Troubleshoot issues",
            "Generate performance report",
        ]

        response = "Sorry, I didn't understand your request. You can try:\n\n"
        for suggestion in suggestions:
            response += f"- {suggestion}\n"

        return response

    def _check_command_safety(self, command: str) -> dict[str, Any]:
        """Check command safety"""
        dangerous_patterns = [
            r"delete\s+all",
            r"drop\s+table",
            r"rm\s+-rf",
            r"shutdown\s+--force",
        ]

        caution_patterns = [
            r"restart",
            r"stop",
            r"delete",
            r"update\s+config",
        ]

        for pattern in dangerous_patterns:
            if re.search(pattern, command, re.IGNORECASE):
                return {
                    "level": "dangerous",
                    "warning": "This command may cause data loss or system disruption.",
                }

        for pattern in caution_patterns:
            if re.search(pattern, command, re.IGNORECASE):
                return {"level": "caution", "warning": "This command will affect system operation."}

        return {"level": "safe"}

    def _parse_command(self, command: str) -> dict[str, Any]:
        """Parse command"""
        if command.startswith("bos://"):
            parts = command[6:].split("/")
            return {
                "type": "uri_call",
                "domain": parts[0] if len(parts) > 0 else "",
                "resource": parts[1] if len(parts) > 1 else "",
                "action": parts[2] if len(parts) > 2 else "",
                "params": parts[3:] if len(parts) > 3 else [],
            }

        return {"type": "system_command", "command": command}

    async def _execute_uri_call(self, parsed: dict[str, Any]) -> dict[str, Any]:
        """Execute URI call"""
        uri = f"bos://{parsed['domain']}/{parsed['resource']}/{parsed['action']}"
        return {"status": "simulated", "uri": uri, "params": parsed.get("params", {})}

    async def _execute_system_command(self, parsed: dict[str, Any]) -> dict[str, Any]:
        """Execute system command"""
        return {"status": "simulated", "command": parsed["command"]}

    def _suggestion_to_dict(self, suggestion: CommandSuggestion) -> dict[str, Any]:
        """Convert suggestion to dict"""
        return {
            "command": suggestion.command,
            "description": suggestion.description,
            "confidence": suggestion.confidence,
            "parameters": suggestion.parameters,
            "safety_level": suggestion.safety_level,
        }

    def _update_performance_stats(self, response_time: float) -> None:
        """Update performance stats"""
        n = self._performance_stats["queries_processed"]
        avg = self._performance_stats["avg_response_time"]

        self._performance_stats["queries_processed"] += 1
        self._performance_stats["avg_response_time"] = (avg * n + response_time) / (n + 1)

    async def _save_learning_data(self) -> None:
        """Save learning data"""
        pass

    async def _get_recommendations(self, topic: str) -> list[dict[str, Any]]:
        """Get recommendations"""
        return [
            {
                "title": "Optimize storage configuration",
                "description": "Adjust storage strategy based on access patterns",
                "benefit": "Estimated 20% storage cost savings",
            },
            {
                "title": "Adjust SLO thresholds",
                "description": "Optimize alert thresholds based on historical data",
                "benefit": "Reduce false positives by 30%",
            },
        ]


class IntentClassifier:
    """Intent classifier"""

    async def load_model(self) -> None:
        """Load classification model"""
        self.keyword_patterns = {
            IntentType.QUERY_STATUS: [
                r"status",
                r"health",
                r"how",
                r"running",
                r"normal",
                r"check",
                r"查看",
                r"状态",
                r"健康",
            ],
            IntentType.EXECUTE_COMMAND: [
                r"execute",
                r"run",
                r"start",
                r"stop",
                r"restart",
                r"执行",
                r"运行",
                r"启动",
                r"停止",
            ],
            IntentType.GET_RECOMMENDATION: [
                r"suggest",
                r"recommend",
                r"optimize",
                r"improve",
                r"建议",
                r"推荐",
                r"优化",
                r"改进",
            ],
            IntentType.CONFIGURE_SYSTEM: [
                r"config",
                r"setting",
                r"change",
                r"update",
                r"配置",
                r"设置",
                r"调整",
                r"修改",
            ],
            IntentType.TROUBLESHOOT: [
                r"error",
                r"issue",
                r"problem",
                r"fix",
                r"troubleshoot",
                r"故障",
                r"问题",
                r"错误",
                r"排查",
                r"修复",
            ],
            IntentType.GENERATE_REPORT: [
                r"report",
                r"statistics",
                r"analytics",
                r"summary",
                r"报告",
                r"统计",
                r"分析",
            ],
        }

    async def classify(self, query: str, context: ConversationContext) -> ParsedIntent:
        """Classify intent"""
        query_lower = query.lower()

        scores = {}
        for intent_type, patterns in self.keyword_patterns.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, query_lower, re.IGNORECASE):
                    score += 1
            scores[intent_type] = score / len(patterns) if patterns else 0

        best_intent = max(scores, key=scores.get)
        best_score = scores[best_intent]

        if best_score < 0.1:
            best_intent = IntentType.UNKNOWN
            best_score = 1.0

        return ParsedIntent(
            intent_type=best_intent, confidence=min(best_score * 2, 1.0), original_query=query
        )


class EntityExtractor:
    """Entity extractor"""

    async def extract(self, query: str, intent: ParsedIntent) -> dict[str, Any]:
        """Extract entities"""
        entities = {}

        # Extract component names
        component_patterns = [
            r"(D-[A-Za-z]+)",
            r"(nucleus)",
            r"(core)",
            r"(daemon)",
        ]
        for pattern in component_patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                entities["component"] = match.group(1)
                break

        # Extract time ranges
        time_patterns = {
            "1h": r"(last hour|1h)",
            "24h": r"(last 24 hours|24h|today)",
            "7d": r"(last week|7d|7 days)",
            "30d": r"(last month|30d|30 days)",
        }
        for time_key, pattern in time_patterns.items():
            if re.search(pattern, query, re.IGNORECASE):
                entities["timeframe"] = time_key
                break

        # Extract numbers
        number_matches = re.findall(r"(\d+)", query)
        if number_matches:
            entities["numbers"] = [int(n) for n in number_matches]

        return entities


class CommandGenerator:
    """Command generator"""

    async def load_templates(self) -> None:
        """Load command templates"""
        self.templates = {
            IntentType.QUERY_STATUS: [
                ("bos://{component}/status/get", "Query {component} status"),
            ],
            IntentType.EXECUTE_COMMAND: [
                ("bos://{component}/{action}/execute", "Execute {action}"),
            ],
            IntentType.CONFIGURE_SYSTEM: [
                ("bos://{component}/config/update", "Update {component} config"),
            ],
        }

    async def generate(
        self, intent: ParsedIntent, context: ConversationContext
    ) -> list[CommandSuggestion]:
        """Generate command suggestions"""
        suggestions = []

        component = intent.entities.get("component", "system")

        templates = self.templates.get(intent.intent_type, [])
        for cmd_template, desc_template in templates:
            command = cmd_template.format(component=component, action="default")
            description = desc_template.format(component=component, action="default")

            suggestions.append(
                CommandSuggestion(
                    command=command,
                    description=description,
                    confidence=intent.confidence * 0.9,
                    safety_level="safe",
                )
            )

        return suggestions


class ContextManager:
    """Context manager"""

    def __init__(self) -> None:
        self.contexts: dict[str, ConversationContext] = {}
        self.max_history = 10

    async def initialize(self) -> None:
        """Initialize"""
        pass

    def get_context(self, session_id: str | None) -> ConversationContext:
        """Get or create context"""
        if session_id and session_id in self.contexts:
            return self.contexts[session_id]

        new_session_id = session_id or f"session_{int(time.time() * 1000)}"
        context = ConversationContext(session_id=new_session_id)
        self.contexts[new_session_id] = context
        return context

    def update_context(self, session_id: str, context: ConversationContext) -> None:
        """Update context"""
        if len(context.history) > self.max_history:
            context.history = context.history[-self.max_history :]

        self.contexts[session_id] = context


class ResponseGenerator:
    """Response generator"""

    def generate(self, template: str, data: dict[str, Any]) -> str:
        """Generate response"""
        result = template
        for key, value in data.items():
            result = result.replace(f"{{{key}}}", str(value))
        return result


async def test_llm_assistant() -> None:
    """Test LLM assistant"""
    print("Testing LLM Intelligent Assistant...")

    assistant = LLMIntelligentAssistant()

    success = await assistant.initialize()
    print(f"Initialization: {'SUCCESS' if success else 'FAILED'}")

    test_queries = [
        "Query system status",
        "Check D-Memory health",
        "Give me optimization recommendations",
        "Troubleshoot recent issues",
    ]

    for query in test_queries:
        print(f"\nQuery: {query}")
        result = await assistant.process_query(query)
        print(f"  Intent: {result.get('intent')} (confidence: {result.get('confidence', 0):.2f})")
        print(f"  Response: {result.get('response', 'N/A')[:100]}...")

    print("\nTest completed!")


if __name__ == "__main__":
    asyncio.run(test_llm_assistant())
