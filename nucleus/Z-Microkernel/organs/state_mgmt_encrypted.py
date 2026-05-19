from __future__ import annotations

"""
---
Type: Organ
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'StateMgmt with AES-256 encryption at rest for sensitive metadata.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# State Mgmt Encrypted ≡ Module
# 内涵 ≝ {State, Mgmt, Encrypted}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, StateMgmtEncrypted)}
# 功能 ⊢ {State_Mgmt, Mgmt_Encrypted, Encrypted_Init}
# =============================================================================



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


def _looks_like_fernet_key(candidate: str) -> bool:
    try:
        Fernet(candidate.encode("ascii"))
    except (TypeError, UnicodeEncodeError, ValueError):
        return False
    return True


def _normalize_key_derivation_salt(salt: bytes | str | None) -> bytes:
    if salt is None:
        msg = (
            "Password-like encryption keys require an explicit "
            "key_derivation_salt or BOS_STATEMGMT_SALT"
        )
        raise ValueError(msg)

    if isinstance(salt, str):
        salt_bytes = salt.encode("utf-8")
    else:
        salt_bytes = salt

    return salt_bytes[
        : EncryptionDefaults.PBKDF2_SALT_LENGTH
    ].ljust(EncryptionDefaults.PBKDF2_SALT_LENGTH, b"\0")


def _derive_fernet_key_from_password(
    key_material: str,
    salt: bytes | str | None,
) -> bytes:
    normalized_salt = _normalize_key_derivation_salt(salt)
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=EncryptionDefaults.PBKDF2_KEY_LENGTH,
        salt=normalized_salt,
        iterations=EncryptionDefaults.PBKDF2_ITERATIONS,
    )
    return base64.urlsafe_b64encode(kdf.derive(key_material.encode()))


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
            encryption_key: Encryption key material. A generated Fernet key
                string/bytes can be used directly. Password-like strings
                require an explicit derivation salt.
                If None, reads from BOS_STATEMGMT_ENCRYPTION_KEY env var.
            key_derivation_salt: Salt for PBKDF2 key derivation.
                Required when encryption_key is password-like text.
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

        # Accept generated Fernet key strings directly; only derive password-like
        # text when an explicit deployment salt is present.
        if isinstance(key_material, str):
            explicit_salt = key_derivation_salt or os.environ.get(
                EncryptionDefaults.ENV_SALT
            )
            if explicit_salt is not None:
                key = _derive_fernet_key_from_password(key_material, explicit_salt)
            elif _looks_like_fernet_key(key_material):
                key = key_material.encode("ascii")
            else:
                key = _derive_fernet_key_from_password(key_material, explicit_salt)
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
        except Exception:  # noqa: BLE001 - decryption can fail via multiple crypto/codec paths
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
        Base64-encoded Fernet key suitable for BOS_STATEMGMT_ENCRYPTION_KEY
        without requiring BOS_STATEMGMT_SALT.
    """
    if not _HAS_CRYPTOGRAPHY:
        raise RuntimeError("cryptography package required")

    key = Fernet.generate_key()
    return key.decode('ascii')
