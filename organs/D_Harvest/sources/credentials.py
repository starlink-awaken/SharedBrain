# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---
from __future__ import annotations

"""
Runtime credential injection for dynamic source authentication

Provides secure runtime credential management for sources that require
dynamic authentication (e.g., OAuth tokens, API keys with expiration).
Credentials are never stored in YAML configuration files.
"""
import json
import logging
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)


@dataclass
class Credential:
    """Runtime credential with metadata"""

    credential_type: str  # e.g., "api_key", "oauth_token", "basic_auth"
    value: str
    expires_at: str | None = None  # ISO timestamp
    metadata: dict[str, Any] | None = None

    def is_valid(self) -> bool:
        """Check if credential is still valid"""
        if not self.value:
            return False

        if self.expires_at:
            try:
                expiry = datetime.fromisoformat(self.expires_at)
                return datetime.now(UTC) < expiry
            except ValueError:
                return False

        return True

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization"""
        return {
            "credential_type": self.credential_type,
            "value": self.value,
            "expires_at": self.expires_at,
            "metadata": self.metadata or {},
        }


class CredentialInjector:
    """
    Runtime credential injection manager

    Provides secure runtime credential management for dynamic sources.
    Credentials are stored separately from source configuration and
    injected at harvest time.
    """

    def __init__(self, credential_dir: Path | None = None):
        """
        Initialize credential injector

        Args:
            credential_dir: Directory for credential files (default: .omc/credentials/)
        """
        self.credential_dir = credential_dir or Path(".omc/credentials")
        self.credential_dir.mkdir(parents=True, exist_ok=True)
        self._memory_cache: dict[str, Credential] = {}

    def _get_credential_path(self, source_id: str) -> Path:
        """Get credential file path for a source"""
        return self.credential_dir / f"{source_id}.json"

    def set_credential(self, source_id: str, credential: Credential) -> bool:
        """
        Store credential for a source

        Args:
            source_id: Source identifier
            credential: Credential to store

        Returns:
            True if credential stored successfully
        """
        try:
            # Store in memory cache
            self._memory_cache[source_id] = credential

            # Store to disk (encrypted in production, plaintext for now)
            credential_path = self._get_credential_path(source_id)
            with open(credential_path, "w") as f:
                json.dump(credential.to_dict(), f, indent=2)

            _log.info(f"Credential stored for source {source_id}")
            return True

        except (OSError, json.JSONDecodeError) as e:
            _log.error(f"Failed to store credential for {source_id}: {e}")
            return False

    def get_credential(self, source_id: str) -> Credential | None:
        """
        Retrieve credential for a source

        Args:
            source_id: Source identifier

        Returns:
            Credential if found and valid, None otherwise
        """
        # Check memory cache first
        if source_id in self._memory_cache:
            credential = self._memory_cache[source_id]
            if credential.is_valid():
                return credential
            else:
                # Remove expired credential
                del self._memory_cache[source_id]

        # Load from disk
        credential_path = self._get_credential_path(source_id)

        if not credential_path.exists():
            return None

        try:
            with open(credential_path) as f:
                data = json.load(f)

            credential = Credential(
                credential_type=data["credential_type"],
                value=data["value"],
                expires_at=data.get("expires_at"),
                metadata=data.get("metadata", {}),
            )

            if credential.is_valid():
                # Cache in memory
                self._memory_cache[source_id] = credential
                return credential
            else:
                _log.warning(f"Credential for {source_id} is expired")
                return None

        except (OSError, json.JSONDecodeError, KeyError) as e:
            _log.error(f"Failed to load credential for {source_id}: {e}")
            return None

    def inject_credentials(self, source_config: dict) -> dict:
        """
        Inject runtime credentials into source configuration

        Args:
            source_config: Source configuration dict

        Returns:
            Configuration with injected credentials (original not modified)
        """
        source_id = source_config.get("id")

        if not source_id:
            return source_config

        credential = self.get_credential(source_id)

        if not credential:
            _log.warning(f"No credentials found for source {source_id}")
            return source_config

        # Clone config to avoid modifying original
        config = source_config.copy()

        # Inject credentials based on type
        if credential.credential_type == "api_key":
            config["headers"] = config.get("headers", {})
            config["headers"]["Authorization"] = f"Bearer {credential.value}"

        elif credential.credential_type == "basic_auth":
            config["auth"] = {
                "username": credential.metadata.get("username", ""),
                "password": credential.value,
            }

        elif credential.credential_type == "oauth_token":
            config["headers"] = config.get("headers", {})
            config["headers"]["Authorization"] = f"OAuth {credential.value}"

        elif credential.credential_type == "custom_header":
            header_name = credential.metadata.get("header_name", "X-API-Key")
            config["headers"] = config.get("headers", {})
            config["headers"][header_name] = credential.value

        _log.info(f"Credentials injected for source {source_id}")
        return config

    def revoke_credential(self, source_id: str) -> bool:
        """
        Revoke credential for a source

        Args:
            source_id: Source identifier

        Returns:
            True if credential revoked successfully
        """
        try:
            # Remove from memory cache
            if source_id in self._memory_cache:
                del self._memory_cache[source_id]

            # Remove from disk
            credential_path = self._get_credential_path(source_id)
            if credential_path.exists():
                credential_path.unlink()

            _log.info(f"Credential revoked for source {source_id}")
            return True

        except OSError as e:
            _log.error(f"Failed to revoke credential for {source_id}: {e}")
            return False
