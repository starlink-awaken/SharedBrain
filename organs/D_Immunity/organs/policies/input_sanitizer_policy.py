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
# Input Sanitizer Policy ≡ Module
# 内涵 ≝ {Input, Sanitizer, Policy}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, InputSanitizerPolicy)}
# 功能 ⊢ {Input_Sanitizer, Sanitizer_Policy, Policy_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

# Regex-based input validation for BOS URIs and payloads.
import re

from organs.D_Immunity.organs.policies import PolicyResult, PolicyVerdict

# BOS URI: bos://domain/resource/action
_BOS_URI_PATTERN = re.compile(
    r"^bos://[A-Za-z][A-Za-z0-9_-]*/[A-Za-z][A-Za-z0-9_/-]*/[A-Za-z][A-Za-z0-9_-]*$"
)

# Dangerous shell metacharacters / injection patterns
_SHELL_INJECTION = re.compile(r"[;&|`$()]|(\.\./){2,}")
_SQL_INJECTION = re.compile(
    r"(?i)(\b(union\s+select|drop\s+table|insert\s+into|delete\s+from|update\s+\w+\s+set)\b|--|;.*--)",
)
_PATH_TRAVERSAL = re.compile(r"(\.\.[\\/]){2,}|[\\/]etc[\\/]passwd|[\\/]proc[\\/]")

# Max payload size (64 KiB)
_MAX_PAYLOAD_SIZE = 65_536


class InputSanitizerPolicy:
    """Validate BOS URIs and request payloads against injection patterns."""

    def __init__(
        self,
        max_payload_size: int = _MAX_PAYLOAD_SIZE,
        extra_deny_patterns: list[re.Pattern] | None = None,
    ) -> None:
        self._max_payload_size = max_payload_size
        self._deny_patterns: list[tuple[str, re.Pattern]] = [
            ("shell_injection", _SHELL_INJECTION),
            ("sql_injection", _SQL_INJECTION),
            ("path_traversal", _PATH_TRAVERSAL),
        ]
        for pat in extra_deny_patterns or []:
            self._deny_patterns.append(("custom", pat))

    def evaluate(self, context: dict) -> PolicyResult:
        """Evaluate input safety.

        context keys:
            uri : str | None — BOS URI to validate
            payload : str | None — raw payload body
        """
        uri: str | None = context.get("uri")
        payload: str | None = context.get("payload")

        # Validate URI format
        if uri is not None:
            if not _BOS_URI_PATTERN.match(uri):
                return PolicyResult(
                    verdict=PolicyVerdict.DENY,
                    policy_name="InputSanitizerPolicy",
                    reason=f"Invalid BOS URI format: {uri!r}",
                    metadata={"field": "uri", "check": "format"},
                )

        # Validate payload size
        if payload is not None and len(payload) > self._max_payload_size:
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="InputSanitizerPolicy",
                reason=f"Payload exceeds max size ({len(payload)} > {self._max_payload_size})",
                metadata={"field": "payload", "check": "size"},
            )

        # Scan for injection patterns
        for text, label in [(uri, "uri"), (payload, "payload")]:
            if text is None:
                continue
            for name, pattern in self._deny_patterns:
                if pattern.search(text):
                    return PolicyResult(
                        verdict=PolicyVerdict.DENY,
                        policy_name="InputSanitizerPolicy",
                        reason=f"{name} pattern detected in {label}",
                        metadata={"field": label, "check": name},
                    )

        return PolicyResult(
            verdict=PolicyVerdict.ALLOW,
            policy_name="InputSanitizerPolicy",
            reason="Input validation passed",
        )
