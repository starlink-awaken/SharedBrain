from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Integrity Check Policy ≡ Module
# 内涵 ≝ {Integrity, Check, Policy}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, IntegrityCheckPolicy)}
# 功能 ⊢ {Integrity_Check, Check_Policy, Policy_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

# SHA-256 file integrity verification.
import hashlib
import os
import threading

from organs.D_Immunity.organs.policies import PolicyResult, PolicyVerdict

_BUF_SIZE = 65_536  # 64 KiB read buffer


class IntegrityCheckPolicy:
    """Verify file integrity via SHA-256 checksums.

    Call ``register_file`` to record a known-good hash, then
    ``evaluate`` to verify current state matches.
    """

    def __init__(self) -> None:
        # path → expected_sha256_hex
        self._registry: dict[str, str] = {}
        self._lock = threading.Lock()

    @staticmethod
    def sha256_file(path: str) -> str:
        """Compute SHA-256 hex digest of *path*."""
        h = hashlib.sha256()
        with open(path, "rb") as f:
            while True:
                chunk = f.read(_BUF_SIZE)
                if not chunk:
                    break
                h.update(chunk)
        return h.hexdigest()

    def register_file(self, path: str, expected_hash: str | None = None) -> str:
        """Register *path* with its expected hash (computed if not given).

        Returns the stored hash.
        """
        digest = expected_hash or self.sha256_file(path)
        with self._lock:
            self._registry[os.path.abspath(path)] = digest
        return digest

    def evaluate(self, context: dict) -> PolicyResult:
        """Verify file integrity.

        context keys:
            path : str — file path to verify
        """
        path: str = context.get("path", "")
        abs_path = os.path.abspath(path)

        with self._lock:
            expected = self._registry.get(abs_path)

        if expected is None:
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="IntegrityCheckPolicy",
                reason=f"File not registered: {path!r}",
                metadata={"path": abs_path},
            )

        if not os.path.exists(abs_path):
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="IntegrityCheckPolicy",
                reason=f"File missing: {path!r}",
                metadata={"path": abs_path, "expected": expected},
            )

        actual = self.sha256_file(abs_path)
        if actual != expected:
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="IntegrityCheckPolicy",
                reason=f"Integrity mismatch for {path!r}: expected {expected[:16]}…, got {actual[:16]}…",
                metadata={"path": abs_path, "expected": expected, "actual": actual},
            )

        return PolicyResult(
            verdict=PolicyVerdict.ALLOW,
            policy_name="IntegrityCheckPolicy",
            reason=f"Integrity verified: {path!r}",
            metadata={"path": abs_path, "hash": actual},
        )

    def registered_files(self) -> list[str]:
        """Return list of registered file paths."""
        with self._lock:
            return list(self._registry.keys())
