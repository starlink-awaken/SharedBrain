from pathlib import Path

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

BaseMembrane = object

class BosConfig(BaseMembrane):
    ROOT: Path
    DAEMON_HOST: str
    DAEMON_PORT: int
    @classmethod
    def daemon_url(cls) -> str: ...
    OLLAMA_URL: str
    LLM_KEY: str | None
    LLM_BASE_URL: str
    LLM_MODEL: str
    HIFI_PATH: str
    MEMORY_DB: str
    ECONOMY_DB: str
    COGNITIVE_DB: str
    AUDIT_DB: str
    TASK_DB: str
    MEMORY_DIR: Path
    WORKSPACE_DIR: Path
    SHARED_DIR: Path
    STAGING_DIR: Path
    QUARANTINE_DIR: Path
    AGENT_QUOTA_BYTES: int
    MAX_SANDBOXES: int
    SOVEREIGN_KEY: str
    USER_CIRCLE: str | None
    DEFAULT_ROLE: str
    AGENT_ROLE: str | None
    NETWORK_ALLOWED: bool
