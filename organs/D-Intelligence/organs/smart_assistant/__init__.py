"""
---
Type: Organ
Layer: L3
Domain: D-Intelligence
Subdomain: smart_assistant
Status: ACTIVE
Version: 1.0.0
Summary: Smart Assistant - Natural language interface for B-OS
Authority: D-Intelligence/AGENTS.md
---
"""

from .core import SmartAssistant, AssistantConfig
from .command_parser import CommandParser, ParsedCommand
from .types import CommandType
from .context_manager import ContextManager, ConversationContext
from .recommendation_engine import RecommendationEngine, Recommendation
from .governance_integration import GovernanceIntegration
from .session_manager import SessionManager, AssistantSession

__all__ = [
    "SmartAssistant",
    "AssistantConfig",
    "CommandParser",
    "ParsedCommand",
    "CommandType",
    "ContextManager",
    "ConversationContext",
    "RecommendationEngine",
    "Recommendation",
    "GovernanceIntegration",
    "SessionManager",
    "AssistantSession",
]
