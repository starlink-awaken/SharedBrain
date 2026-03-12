"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import logging
from datetime import UTC, datetime

from .role_cache import RoleCache
from .role_profile import Permissions, Personality, RoleProfile, RoleState, RoleType
from .role_storage import RoleStorage, RoleStorageError

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import (
            BaseMembrane,  # type: ignore[no-redef]
        )
    except ImportError:
        class BaseMembrane:  # type: ignore[no-redef]
            """Fallback stub when nucleus is not importable."""
            def __init__(self, metadata_path: str = "unknown", **kwargs) -> None:
                pass
            def validate_internal_state(self) -> bool:
                return True

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Memory_Organ ≡ Memory_System
# 内涵 ≝ {Store, Retrieve, Index, Compact}
# 外延 ≝ {m | m ∈ D-Memory ∧ persists(m, Knowledge)}
# 功能 ⊢ {StoreMemories, RetrieveMemories, MaintainIndex}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# 👨‍💼 角色管理器 (Role Manager)
# 目的: 提供角色操作的统一 API，结合存储和缓存层

_log = logging.getLogger(__name__)


class RoleManagerError(Exception):
    """Base exception for RoleManager"""

    pass


class RoleNotFoundError(RoleManagerError):
    """Role not found"""

    pass


class ValidationError(RoleManagerError):
    """Data validation error"""

    pass


class RoleManager(BaseMembrane):
    """
    Role Manager - The unified API for role operations.
    Combines Storage and Cache layers.
    """

    def __init__(self, db_path: str, cache_size: int = 100):
        super().__init__(metadata_path="organs/D-Memory/organs/role_manager.py")
        self.storage = RoleStorage(db_path)
        self.cache = RoleCache(max_size=cache_size)

    def validate_internal_state(self) -> bool:
        """BaseMembrane compliance: verify storage is accessible."""
        try:
            return self.storage is not None
        except Exception:  # noqa: BLE001
            return False

    def create_role(
        self,
        name: str,
        role_type: RoleType,
        personality: dict,
        permissions: dict,
        metadata: dict = None,
    ) -> str:
        """
        Create a new role profile.

        Args:
            name: Display name
            role_type: RoleType enum
            personality: Dict matching Personality fields
            permissions: Dict matching Permissions fields
            metadata: Optional metadata dict

        Returns:
            The role_id of the created role.
        """
        # 1. Generate ID
        import hashlib
        import time

        # Use name, type and timestamp to generate unique ID
        data = f"{name}-{role_type.value}-{time.time()}"
        hash_val = hashlib.sha256(data.encode()).hexdigest()[:12]
        role_id = f"{role_type.value}-{hash_val}"

        # 2. Build Profile
        try:
            profile = RoleProfile(
                role_id=role_id,
                name=name,
                type=role_type,
                version="1.0.0",
                created_at=datetime.now(UTC),
                updated_at=datetime.now(UTC),
                personality=Personality(**personality),
                permissions=Permissions(**permissions),
                state=RoleState(
                    current_task=None,
                    active_worker=None,
                    last_active=datetime.now(UTC),
                    session_count=0,
                    status="active",
                ),
                metadata=metadata or {},
            )
        except TypeError as e:
            raise ValidationError(f"Invalid profile data: {e}") from e

        # 3. Validate
        if not profile.validate():
            raise ValidationError("Invalid profile configuration")

        # 4. Store
        try:
            self.storage.create(profile)
        except RoleStorageError as e:
            raise RoleManagerError(f"Storage error: {e}") from e

        # 5. Cache
        self.cache.put(role_id, profile)

        return role_id

    def get_role(self, role_id: str) -> RoleProfile | None:
        """
        Get a role profile by ID.
        Checks cache first, then storage.
        Uses double-check locking to prevent race conditions.
        """
        # 1. Check Cache (first check - no lock)
        profile = self.cache.get(role_id)
        if profile:
            return profile

        # 2. Acquire lock and check cache again (double-check)
        with self.cache._lock:
            profile = self.cache.get(role_id)
            if profile:
                return profile

            # 3. Load from Storage
            profile = self.storage.get(role_id)
            if profile:
                self.cache.put(role_id, profile)

        return profile

    def update_role(self, role_id: str, updates: dict) -> bool:
        """
        Update an existing role.
        Only updates provided fields.
        """
        # 1. Get current
        profile = self.get_role(role_id)
        if not profile:
            raise RoleNotFoundError(f"Role {role_id} not found")

        # 2. Apply updates
        # This is a shallow update. For nested objects (personality, etc),
        # the caller must provide the full object or we need deeper merge logic.
        # For Phase 1, we assume full object replacement for nested fields if provided.

        if "name" in updates:
            profile.name = updates["name"]

        if "type" in updates:
            profile.type = RoleType(updates["type"])

        if "personality" in updates:
            profile.personality = Personality(**updates["personality"])

        if "permissions" in updates:
            profile.permissions = Permissions(**updates["permissions"])

        if "state" in updates:
            # State might need careful handling
            state_data = updates["state"]
            profile.state = RoleState(**state_data)

        if "metadata" in updates:
            profile.metadata.update(updates["metadata"])

        # 3. Validate
        if not profile.validate():
            raise ValidationError("Invalid updates result in invalid profile")

        # 4. Store
        try:
            self.storage.update(profile)
        except RoleStorageError as e:
            raise RoleManagerError(f"Update failed: {e}") from e

        # 5. Invalidate Cache (or update it)
        # Invalidating is safer to ensure consistency
        self.cache.invalidate(role_id)
        self.cache.put(role_id, profile)

        return True

    def delete_role(self, role_id: str) -> bool:
        """
        Delete a role (soft delete).
        """
        try:
            result = self.storage.delete(role_id)
            if result:
                self.cache.invalidate(role_id)
            return result
        except RoleStorageError as e:
            raise RoleManagerError(f"Delete failed: {e}") from e

    def list_roles(
        self,
        role_type: RoleType | None = None,
        status: str = "active",
        limit: int = 100,
        offset: int = 0,
    ) -> list[RoleProfile]:
        """
        List roles with filters.
        """
        return self.storage.list_roles(role_type, status, limit, offset)

    def search_roles(self, query: str, limit: int = 100) -> list[RoleProfile]:
        """基于名称模糊搜索角色 (使用存储层索引优化)"""
        return self.storage.search(query, limit=limit)
