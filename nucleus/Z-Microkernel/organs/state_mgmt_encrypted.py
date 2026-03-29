"""
---
Type: Organ
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'StateMgmt with AES-256 encryption at rest for sensitive metadata.'
---
"""

from __future__ import annotations

import base64
import json
import logging
import os
from typing import Any

from nucleus.Z_Microkernel.constants import (
    EncryptionDefaults,
    StateMgmtDefaults,
)
from nucleus.Z_Microkernel.organs.state_mgmt import (
    StateMgmt,
    StateTransition,
    StateType,
    TransitionStatus,
)

_log = logging.getLogger(__name__)

# Optional encryption support
try:
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    _HAS_CRYPTOGRAPHY = True
except ImportError:
    _HAS_CRYPTOGRAPHY = False
    Fernet = None
    PBKDF2HMAC = None
    hashes = None


class EncryptedStateMgmt(StateMgmt):
    """StateMgmt with AES-256 encryption at rest.
    
    This class extends StateMgmt to provide transparent encryption
    for sensitive metadata stored in SQLite. The encryption is
    applied to:
    - Metadata in transitions
    - Metadata in state records
    
    Non-encrypted fields:
    - entity_id (needed for lookups)
    - state values (needed for state machine logic)
    - timestamps (needed for querying)
    - status (needed for state tracking)
    
    Attributes:
        _cipher: Fernet cipher instance for encryption/decryption.
        _encryption_enabled: Whether encryption is active.
    """

    def __init__(
        self,
        db_path: str | None = None,
        encryption_key: str | bytes | None = None,
        key_derivation_salt: bytes | None = None,
    ) -> None:
        """Initialize encrypted state management.
        
        Args:
            db_path: Path to SQLite database.
            encryption_key: Encryption key (string password or bytes).
                If None, reads from BOS_STATEMGMT_ENCRYPTION_KEY env var.
            key_derivation_salt: Salt for PBKDF2 key derivation.
                If None, uses default or generates from env.
        """
        super().__init__(db_path=db_path)

        if not _HAS_CRYPTOGRAPHY:
            _log.warning(
                "[EncryptedStateMgmt] cryptography not installed, "
                "encryption disabled"
            )
            self._cipher = None
            self._encryption_enabled = False
            return

        # Get or derive encryption key
        key_material = encryption_key or os.environ.get(
            EncryptionDefaults.ENV_ENCRYPTION_KEY
        )

        if not key_material:
            _log.warning(
                "[EncryptedStateMgmt] No encryption key provided, "
                "running in plaintext mode"
            )
            self._cipher = None
            self._encryption_enabled = False
            return

        # Derive key if string password provided
        if isinstance(key_material, str):
            salt = key_derivation_salt or os.environ.get(
                EncryptionDefaults.ENV_SALT,
                EncryptionDefaults.DEFAULT_SALT
            )
            if isinstance(salt, str):
                salt = salt.encode('utf-8')

            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=EncryptionDefaults.PBKDF2_KEY_LENGTH,
                salt=salt[:EncryptionDefaults.PBKDF2_SALT_LENGTH].ljust(EncryptionDefaults.PBKDF2_SALT_LENGTH, b'\0'),
                iterations=EncryptionDefaults.PBKDF2_ITERATIONS,
            )
            key = base64.urlsafe_b64encode(kdf.derive(key_material.encode()))
        else:
            key = key_material

        self._cipher = Fernet(key)
        self._encryption_enabled = True

        _log.info(
            f"[EncryptedStateMgmt] Initialized with encryption enabled, "
            f"db={self._db_path}"
        )

    def _encrypt_metadata(self, metadata: dict[str, Any]) -> str:
        """Encrypt metadata dictionary.
        
        Args:
            metadata: Dictionary to encrypt.
            
        Returns:
            Base64-encoded encrypted string, or JSON if encryption disabled.
        """
        if not self._encryption_enabled or self._cipher is None:
            return json.dumps(metadata)

        plaintext = json.dumps(metadata).encode('utf-8')
        ciphertext = self._cipher.encrypt(plaintext)
        return base64.urlsafe_b64encode(ciphertext).decode('ascii')

    def _decrypt_metadata(self, data: str) -> dict[str, Any]:
        """Decrypt metadata string.
        
        Args:
            data: Base64-encoded encrypted string or JSON.
            
        Returns:
            Decrypted dictionary, or JSON parsed if not encrypted.
        """
        if not data:
            return {}

        if not self._encryption_enabled or self._cipher is None:
            return json.loads(data)

        try:
            # Try to decrypt
            ciphertext = base64.urlsafe_b64decode(data.encode('ascii'))
            plaintext = self._cipher.decrypt(ciphertext)
            return json.loads(plaintext.decode('utf-8'))
        except Exception:
            # If decryption fails, assume plaintext JSON (migration case)
            try:
                return json.loads(data)
            except json.JSONDecodeError:
                _log.error("[EncryptedStateMgmt] Failed to decrypt metadata")
                return {"_decryption_error": True}

    def _persist_transition(self, transition: StateTransition) -> None:
        """Persist transition with encrypted metadata."""
        encrypted_metadata = self._encrypt_metadata(transition.metadata)

        self._connection.execute(
            """
            INSERT INTO transitions
            (entity_id, from_state, to_state, state_type, timestamp, metadata, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                transition.entity_id,
                transition.from_state,
                transition.to_state,
                transition.state_type.name,
                transition.timestamp,
                encrypted_metadata,
                transition.status.name,
            ),
        )
        self._connection.commit()

    def _update_state(
        self,
        entity_id: str,
        state: str,
        state_type: StateType,
        metadata: dict[str, Any],
    ) -> None:
        """Update state with encrypted metadata."""
        encrypted_metadata = self._encrypt_metadata(metadata)

        self._connection.execute(
            """
            INSERT OR REPLACE INTO states
            (entity_id, state, state_type, updated_at, metadata)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                entity_id,
                state,
                state_type.name,
                __import__('time').time(),
                encrypted_metadata,
            ),
        )
        self._connection.commit()

    def get_history(
        self,
        entity_id: str,
        limit: int = StateMgmtDefaults.DEFAULT_HISTORY_LIMIT,
    ) -> list[StateTransition]:
        """Get transition history with decrypted metadata."""
        transitions = []
        rows = self._connection.execute(
            """
            SELECT entity_id, from_state, to_state, state_type,
                   timestamp, metadata, status
            FROM transitions
            WHERE entity_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
            """,
            (entity_id, limit),
        ).fetchall()

        for row in rows:
            transitions.append(
                StateTransition(
                    entity_id=row[0],
                    from_state=row[1],
                    to_state=row[2],
                    state_type=StateType[row[3]],
                    timestamp=row[4],
                    metadata=self._decrypt_metadata(row[5]) if row[5] else {},
                    status=TransitionStatus[row[6]],
                )
            )

        return transitions

    def get_encryption_status(self) -> dict[str, Any]:
        """Get encryption status information.
        
        Returns:
            Dictionary with encryption configuration.
        """
        return {
            "encryption_enabled": self._encryption_enabled,
            "has_cipher": self._cipher is not None,
            "cryptography_available": _HAS_CRYPTOGRAPHY,
        }


def generate_encryption_key() -> str:
    """Generate a new random encryption key.
    
    Returns:
        Base64-encoded encryption key suitable for BOS_STATEMGMT_ENCRYPTION_KEY.
    """
    if not _HAS_CRYPTOGRAPHY:
        raise RuntimeError("cryptography package required")

    key = Fernet.generate_key()
    return key.decode('ascii')
