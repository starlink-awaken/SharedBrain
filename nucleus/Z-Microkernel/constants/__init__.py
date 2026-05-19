from __future__ import annotations

"""
---
Type: Module
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'B-OS constants and configuration defaults.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================



# Re-export database configuration
from nucleus.Z_Microkernel.constants.database_config import (
    ConnectionPoolConfig,
    DatabaseConfig,
    SQLiteConfig,
)

# Re-export logging configuration
from nucleus.Z_Microkernel.constants.logging_config import (
    ComponentLogger,
    LoggingConfig,
)


# StateMgmt Constants
class StateMgmtDefaults:
    """Default values for StateMgmt."""

    # Database
    DEFAULT_DB_NAME: str = "state_mgmt.db"

    # Validation Limits
    MAX_ENTITY_ID_LENGTH: int = 256
    MAX_STATE_LENGTH: int = 128
    MAX_METADATA_LENGTH: int = 4096

    # Performance
    MAX_IN_MEMORY_TRANSITIONS: int = 1000
    DEFAULT_HISTORY_LIMIT: int = 100

    # SQLite Settings
    SQLITE_TIMEOUT: float = 30.0
    SQLITE_WAL_MODE: bool = True
    SQLITE_SYNCHRONOUS: str = "NORMAL"


# DHT Federation Constants
class DHTDefaults:
    """Default values for DHT Federation Router."""

    # Connection Pool
    HTTP_KEEPALIVE_CONNECTIONS: int = 10
    HTTP_MAX_CONNECTIONS: int = 20
    HTTP_TIMEOUT_SECONDS: float = 30.0

    # Replication
    DEFAULT_REPLICATION_FACTOR: int = 3
    DEFAULT_VIRTUAL_NODES: int = 150

    # Validation Limits
    MAX_DOMAIN_LENGTH: int = 128
    MAX_RESOURCE_LENGTH: int = 256
    MAX_ACTION_LENGTH: int = 128

    # Hash Display
    HASH_PREFIX_LENGTH: int = 16


# Encryption Constants
class EncryptionDefaults:
    """Default values for encryption."""

    # Key Derivation
    PBKDF2_ITERATIONS: int = 100000
    PBKDF2_SALT_LENGTH: int = 16
    PBKDF2_KEY_LENGTH: int = 32

    # Environment Variables
    ENV_ENCRYPTION_KEY: str = "BOS_STATEMGMT_ENCRYPTION_KEY"
    ENV_SALT: str = "BOS_STATEMGMT_SALT"


# Semantic Cache Constants
class SemanticCacheDefaults:
    """Default values for SemanticCache."""

    # Similarity
    DEFAULT_SIMILARITY_THRESHOLD: float = 0.85
    EXACT_MATCH_THRESHOLD: float = 1.0

    # Cache Settings
    DEFAULT_TTL_SECONDS: int = 3600  # 1 hour
    DEFAULT_MAX_SIZE: int = 10000

    # Embedding
    DEFAULT_VECTOR_SIZE: int = 128
    EMBEDDING_HASH_BYTES: int = 4  # 128 / 4 = 32 floats
    EMBEDDING_HASH_BASE: int = 16
    EMBEDDING_DISPLAY_CHARS: int = 30  # For debug display


# Intent Classification Constants
class IntentClassifierDefaults:
    """Default values for Intent Classifier."""

    # Cache
    CACHE_SIMILARITY_THRESHOLD: float = 0.95
    CACHE_TTL_SECONDS: int = 3600
    CACHE_MAX_SIZE: int = 10000

    # Confidence Levels
    CONFIDENCE_HIGH: float = 0.9
    CONFIDENCE_MEDIUM: float = 0.7
    CONFIDENCE_LOW: float = 0.5


# Timeout Constants
class TimeoutDefaults:
    """Default timeout values."""

    # Database
    DB_CONNECTION: float = 10.0
    DB_BUSY_TIMEOUT: int = 5000  # milliseconds

    # HTTP
    HTTP_CONNECTION: float = 30.0
    HTTP_HEALTH_CHECK: float = 2.0

    # LLM
    LLM_REQUEST: float = 60.0
    LLM_RETRY: float = 5.0


# Re-export all for convenience
__all__ = [
    # Database
    "DatabaseConfig",
    "SQLiteConfig",
    "ConnectionPoolConfig",
    # Logging
    "LoggingConfig",
    "ComponentLogger",
    # Component defaults
    "StateMgmtDefaults",
    "DHTDefaults",
    "EncryptionDefaults",
    "SemanticCacheDefaults",
    "IntentClassifierDefaults",
    "TimeoutDefaults",
]
