from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional, Set
import fnmatch

class Action(Enum):
    """Operation types"""
    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"
    DELETE = "delete"
    ADMIN = "admin"
    ALL = "*"

class Resource(Enum):
    """Resource types"""
    MEMORY = "memory"
    FILESYSTEM = "filesystem"
    NETWORK = "network"
    PROCESS = "process"
    ROLE = "role"
    SYSTEM = "system"
    ALL = "*"

class Effect(Enum):
    """Permission effect"""
    ALLOW = "allow"
    DENY = "deny"

@dataclass
class Permission:
    """
    A single permission rule.
    """
    action: str  # Can be wildcard
    resource: str  # Can be wildcard path, e.g. "filesystem:/tmp/*"
    effect: Effect = Effect.ALLOW
    
    def matches(self, action: str, resource: str) -> bool:
        """
        Check if this permission matches the requested action and resource.
        """
        # Check action
        action_match = (self.action == "*") or (self.action == action)
        if not action_match:
            return False
            
        # Check resource (support simple glob)
        # Assuming resource format "type:path" or just "type"
        resource_match = fnmatch.fnmatch(resource, self.resource)
        
        return resource_match

@dataclass
class RolePolicy:
    """
    Collection of permissions for a role.
    """
    role_id: str
    permissions: List[Permission] = field(default_factory=list)
    parent_role_id: Optional[str] = None  # For inheritance
    
    def add_permission(self, action: str, resource: str, effect: Effect = Effect.ALLOW):
        self.permissions.append(Permission(action, resource, effect))
        
    def check_local(self, action: str, resource: str) -> Optional[Effect]:
        """
        Check local permissions.
        Returns:
            Effect.DENY if explicitly denied.
            Effect.ALLOW if explicitly allowed.
            None if no matching rule found.
        """
        allow_found = False
        
        for perm in self.permissions:
            if perm.matches(action, resource):
                if perm.effect == Effect.DENY:
                    return Effect.DENY
                if perm.effect == Effect.ALLOW:
                    allow_found = True
                    
        return Effect.ALLOW if allow_found else None

    def to_dict(self) -> dict:
        return {
            "role_id": self.role_id,
            "parent_role_id": self.parent_role_id,
            "permissions": [
                {
                    "action": p.action,
                    "resource": p.resource,
                    "effect": p.effect.value
                }
                for p in self.permissions
            ]
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'RolePolicy':
        policy = cls(
            role_id=data["role_id"],
            parent_role_id=data.get("parent_role_id")
        )
        for p_data in data.get("permissions", []):
            policy.add_permission(
                p_data["action"],
                p_data["resource"],
                Effect(p_data["effect"])
            )
        return policy
