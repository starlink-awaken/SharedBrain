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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================


from .command_parser import CommandParser, ParsedCommand
from .context_manager import ContextManager, ConversationContext
from .core import AssistantConfig, SmartAssistant
from .governance_integration import GovernanceIntegration
from .recommendation_engine import Recommendation, RecommendationEngine
from .session_manager import AssistantSession, SessionManager
from .types import CommandType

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
