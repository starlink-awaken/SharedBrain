from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Constraint: "All access must be authorized through Policy Engine"
Summary: "PolicyParser - Layer P: Access control and constraint enforcement"
Tags:
- nks
- policy-engine
- rbac
- access-control
Authority: organs/D-Memory/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Policy Parser ≡ Parser
# 内涵 ≝ {Policy, Parser}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, PolicyParser)}
# 功能 ⊢ {Policy_Parser, Init_Policy, Validate_Parser}
# =============================================================================

_log = logging.getLogger(__name__)


class AccessLevel(Enum):
    """RBAC access levels."""

    NONE = 0
    READ = 1
    WRITE = 2
    ADMIN = 3


@dataclass
class Role:
    """Represents a system role with permissions."""

    role_name: str
    access_level: AccessLevel
    allowed_paths: list[str] = field(default_factory=list)
    allowed_operations: list[str] = field(default_factory=list)
    constraints: dict = field(default_factory=dict)


@dataclass
class PolicyRule:
    """Represents an executable policy rule."""

    rule_id: str
    rule_type: str  # 'R0-ACT', 'R5-ACT', etc.
    description: str
    pattern: str  # Regex pattern for matching
    action: str  # 'allow', 'deny', 'audit'
    target_paths: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)


@dataclass
class AccessRequest:
    """Represents an access request for authorization."""

    requester_role: str
    operation: str  # 'read', 'write', 'delete', 'execute'
    target_path: str
    context: dict = field(default_factory=dict)


@dataclass
class AccessDecision:
    """Represents an authorization decision."""

    allowed: bool
    reason: str
    rule_id: str | None = None
    access_level: AccessLevel = AccessLevel.NONE
    metadata: dict = field(default_factory=dict)


class SOULParser(BaseMembrane):
    """Parser for docs/archive/root_cleanup_20260428/SOUL.md and related policy files."""

    def __init__(self) -> None:
        """Initialize SOUL Parser."""
        super().__init__()
        self.rules: list[PolicyRule] = []

    def parse_rule_block(self, content: str) -> list[PolicyRule]:
        """
        Parse rule blocks from markdown content.

        Expected format:
        ```rule
        Rule-ID: R0-ACT-SYS-01
        Type: Constraint
        Description: System invariant
        Pattern: bos://Z-Spore/dna/**
        Action: deny
        ```

        Args:
            content: Markdown content to parse

        Returns:
            List of parsed PolicyRules
        """
        rules = []

        # Find all code blocks marked as 'rule'
        pattern = r"```rule\s*\n(.*?)```"
        matches = re.findall(pattern, content, re.DOTALL)

        for match in matches:
            rule = self._parse_single_rule(match)
            if rule:
                rules.append(rule)

        return rules

    def _parse_single_rule(self, block: str) -> PolicyRule | None:
        """Parse a single rule block."""
        fields = {}

        for line in block.split("\n"):
            line = line.strip()
            if ":" in line:
                key, value = line.split(":", 1)
                fields[key.strip().lower()] = value.strip()

        rule_id = fields.get("rule-id", fields.get("rule_id", ""))
        rule_type = fields.get("type", "generic")
        description = fields.get("description", "")
        pattern = fields.get("pattern", "*")
        action = fields.get("action", "allow")

        if not rule_id:
            return None

        return PolicyRule(
            rule_id=rule_id,
            rule_type=rule_type,
            description=description,
            pattern=pattern,
            action=action,
            target_paths=[pattern],
        )

    def parse_rbac_section(self, content: str) -> dict[str, Role]:
        """
        Parse RBAC section from markdown.

        Expected format:
        ## Roles
        ### @Admin
        Access: ADMIN
        Paths: bos://**
        Operations: read,write,delete,execute

        ### @Builder
        Access: WRITE
        Paths: bos://organs/**
        Operations: read,write
        """
        roles = {}

        # Find role definitions
        # Stop at any markdown header (## or ###) to avoid capturing rule blocks
        role_pattern = r"###\s*(@\w+)\s*\n.*?Access:\s*(\w+)\s*\n.*?Paths:\s*(.+?)\s*\n.*?Operations:\s*(.+?)(?=\n##|\n###|\Z)"
        matches = re.findall(role_pattern, content, re.DOTALL)

        for match in matches:
            role_name, access_level, paths_str, ops_str = match

            try:
                level = AccessLevel[access_level.upper()]
            except KeyError:
                level = AccessLevel.READ

            paths = [p.strip() for p in paths_str.split(",")]
            operations = [o.strip() for o in ops_str.split(",")]

            roles[role_name] = Role(
                role_name=role_name,
                access_level=level,
                allowed_paths=paths,
                allowed_operations=operations,
            )

        return roles


class PolicyEngine(BaseMembrane):
    """
    PolicyEngine - Layer P of NKS

    Provides access control and constraint enforcement for the NKS system.
    Parses docs/archive/root_cleanup_20260428/SOUL.md to generate executable rules and evaluates access requests.
    """

    def __init__(self, soul_path: str | None = None) -> None:
        """
        Initialize PolicyEngine.

        Args:
            soul_path: Path to docs/archive/root_cleanup_20260428/SOUL.md file (default: ../../../../docs/archive/root_cleanup_20260428/SOUL.md)
        """
        metadata_path = "organs/D-Memory/organs/nks/policy_parser.py"
        super().__init__(metadata_path=metadata_path)

        self.parser = SOULParser()
        self.rules: list[PolicyRule] = []
        self.roles: dict[str, Role] = {}

        if soul_path is None:
            # Default to project root docs/archive/root_cleanup_20260428/SOUL.md
            soul_path = str(Path(__file__).parent.parent.parent.parent.parent / "docs/archive/root_cleanup_20260428/SOUL.md")

        self.soul_path = Path(soul_path)

        self._load_policies()
        self._deduct_metabolic_tax(amount=5.0)

    def _load_policies(self) -> None:
        """Load and parse policies from docs/archive/root_cleanup_20260428/SOUL.md."""
        if not self.soul_path.exists():
            # Use default policies if docs/archive/root_cleanup_20260428/SOUL.md not found
            self._load_default_policies()
            return

        with open(self.soul_path, encoding="utf-8") as f:
            content = f.read()

        self.rules = self.parser.parse_rule_block(content)
        self.roles = self.parser.parse_rbac_section(content)

    def _load_default_policies(self) -> None:
        """Load default fallback policies."""
        # Default deny-all rule
        self.rules.append(
            PolicyRule(
                rule_id="DEFAULT-DENY",
                rule_type="default",
                description="Default deny all access",
                pattern="**",
                action="deny",
            )
        )

        # Default roles
        self.roles["@SYSTEM"] = Role(
            role_name="@SYSTEM",
            access_level=AccessLevel.ADMIN,
            allowed_paths=["bos://**"],
            allowed_operations=["read", "write", "delete", "execute"],
        )

    def add_rule(self, rule: PolicyRule) -> None:
        """Add a policy rule."""
        self.rules.append(rule)

    def add_role(self, role: Role) -> None:
        """Add an RBAC role."""
        self.roles[role.role_name] = role

    def _pattern_matches(self, pattern: str, target: str) -> bool:
        """
        Check if a glob pattern matches a target.

        Supports:
        - * for any single path component
        - ** for any number of path components
        """
        # Convert glob pattern to regex
        # Important: replace ** first to avoid replacing the * in the regex replacement
        regex_pattern = pattern.replace("**", "##WILDCARD##")  # Temporary placeholder
        regex_pattern = regex_pattern.replace("*", "[^/]*")  # Replace single *
        regex_pattern = regex_pattern.replace("##WILDCARD##", ".*")  # Replace **
        regex_pattern = f"^{regex_pattern}$"

        return re.match(regex_pattern, target) is not None

    def _get_role(self, role_name: str) -> Role | None:
        """Get a role by name."""
        # Normalize role name
        if not role_name.startswith("@"):
            role_name = f"@{role_name}"

        return self.roles.get(role_name)

    def authorize(self, request: AccessRequest) -> AccessDecision:
        """
        Authorize an access request.

        Args:
            request: AccessRequest to evaluate

        Returns:
            AccessDecision with authorization result
        """
        # Get requester role
        role = self._get_role(request.requester_role)

        if not role:
            return AccessDecision(
                allowed=False,
                reason=f"Unknown role: {request.requester_role}",
                access_level=AccessLevel.NONE,
            )

        # Check operation access level
        operation_levels = {
            "read": AccessLevel.READ,
            "write": AccessLevel.WRITE,
            "delete": AccessLevel.WRITE,
            "execute": AccessLevel.ADMIN,
        }

        required_level = operation_levels.get(request.operation.lower(), AccessLevel.READ)

        if role.access_level.value < required_level.value:
            return AccessDecision(
                allowed=False,
                reason=f"Insufficient access level: {role.access_level.name} < {required_level.name}",
                access_level=role.access_level,
            )

        # Check path permissions
        path_allowed = False
        for allowed_pattern in role.allowed_paths:
            if self._pattern_matches(allowed_pattern, request.target_path):
                path_allowed = True
                break

        if not path_allowed:
            return AccessDecision(
                allowed=False,
                reason=f"Path not allowed: {request.target_path}",
                access_level=role.access_level,
            )

        # Check operation permissions
        if request.operation.lower() not in [o.lower() for o in role.allowed_operations]:
            return AccessDecision(
                allowed=False,
                reason=f"Operation not allowed: {request.operation}",
                access_level=role.access_level,
            )

        # Check policy rules
        for rule in self.rules:
            if self._pattern_matches(rule.pattern, request.target_path):
                if rule.action == "deny":
                    return AccessDecision(
                        allowed=False,
                        reason=f"Denied by rule: {rule.rule_id}",
                        rule_id=rule.rule_id,
                        access_level=role.access_level,
                    )
                elif rule.action == "audit":
                    # Allow but log
                    return AccessDecision(
                        allowed=True,
                        reason=f"Allowed (audited by rule: {rule.rule_id})",
                        rule_id=rule.rule_id,
                        access_level=role.access_level,
                        metadata={"audited": True},
                    )

        # Default allow if no deny rules matched
        return AccessDecision(allowed=True, reason="Access granted", access_level=role.access_level)

    def check_file_access(
        self, requester_role: str, operation: str, file_path: str
    ) -> AccessDecision:
        """
        Convenience method for file access checks.

        Args:
            requester_role: Role requesting access
            operation: Operation type
            file_path: File path (bos:// format)

        Returns:
            AccessDecision
        """
        request = AccessRequest(
            requester_role=requester_role, operation=operation, target_path=file_path
        )

        return self.authorize(request)

    def check_graph_access(
        self, requester_role: str, operation: str, entity_id: str | None = None
    ) -> AccessDecision:
        """
        Convenience method for knowledge graph access checks.

        Args:
            requester_role: Role requesting access
            operation: Operation type
            entity_id: Optional entity ID

        Returns:
            AccessDecision
        """
        target = "bos://D-Memory/graph"
        if entity_id:
            target = f"{target}/entities/{entity_id}"

        request = AccessRequest(
            requester_role=requester_role, operation=operation, target_path=target
        )

        return self.authorize(request)

    def get_policies_summary(self) -> dict:
        """Get summary of loaded policies."""
        return {
            "rules_count": len(self.rules),
            "roles_count": len(self.roles),
            "roles": {name: role.access_level.name for name, role in self.roles.items()},
            "rule_types": {},
        }

    def ping(self) -> bool:
        """Health check for PolicyEngine."""
        try:
            return len(self.rules) > 0 or len(self.roles) > 0
        except (TypeError, ValueError, AttributeError):
            return False
