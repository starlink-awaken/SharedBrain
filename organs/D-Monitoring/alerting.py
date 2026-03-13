from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L3
Summary: Webhook-based alerting for B-OS events. Supports Slack and Discord. (M3/WS-H)
Tags:
  - monitoring
  - alerting
  - webhook
  - slack
  - discord
---

Webhook-based alerting for B-OS events.

Provides:
- ``Alert``          — immutable alert data object
- ``AlertRule``      — rule definition with condition and cooldown
- ``WebhookAlerter`` — dispatches alerts to Slack or Discord via HTTP
- ``AlertManager``   — evaluates rules, manages cooldowns, fires alerts
- ``load_alert_rules`` — loads rules from a YAML config file
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Alerting ≡ Module
# 内涵 ≝ {Alert, AlertRule, WebhookAlerter, AlertManager}
# 外延 ≝ {e | e ∈ D-Monitoring ∧ implements(e, Alerting)}
# 功能 ⊢ {Evaluate_Rules, Fire_Alert, Send_Webhook, Load_Rules}
# =============================================================================

import logging
import re
import time
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Optional dependencies — degrade gracefully
# ---------------------------------------------------------------------------

try:
    import httpx as _httpx

    _HAS_HTTPX = True
except ImportError:
    _httpx = None  # type: ignore[assignment]
    _HAS_HTTPX = False

try:
    import yaml as _yaml

    _HAS_YAML = True
except ImportError:
    _yaml = None  # type: ignore[assignment]
    _HAS_YAML = False

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass


# ===========================================================================
# Data classes
# ===========================================================================


@dataclass
class Alert:
    """An alert that has been triggered."""

    name: str
    severity: Literal["info", "warning", "critical"]
    message: str
    labels: dict[str, str] = field(default_factory=dict)
    fired_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass
class AlertRule:
    """A named alert rule with a condition expression and cooldown."""

    name: str
    condition: str  # human-readable: "eu_balance < 100"
    severity: Literal["info", "warning", "critical"]
    message: str = ""
    cooldown_seconds: int = 300  # don't re-fire within this window


# ===========================================================================
# Condition evaluator
# ===========================================================================

# Simple safe evaluator: supports <, >, <=, >=, ==, !=
_CONDITION_RE = re.compile(
    r"^\s*(?P<metric>[a-zA-Z_][a-zA-Z0-9_]*)\s*"
    r"(?P<op>[<>]=?|[!=]=)\s*"
    r"(?P<value>-?\d+(?:\.\d+)?)\s*$"
)


def _evaluate_condition(condition: str, metrics: dict[str, float]) -> bool:
    """Safely evaluate a simple comparison condition against a metrics dict.

    Supports operators: ``<``, ``>``, ``<=``, ``>=``, ``==``, ``!=``.

    Returns False if the metric is not present or the condition is unparseable.
    """
    m = _CONDITION_RE.match(condition)
    if not m:
        _log.warning("[AlertManager] Unparseable condition: %r", condition)
        return False

    metric_name = m.group("metric")
    op = m.group("op")
    threshold = float(m.group("value"))

    if metric_name not in metrics:
        return False

    actual = metrics[metric_name]
    ops: dict[str, bool] = {
        "<": actual < threshold,
        ">": actual > threshold,
        "<=": actual <= threshold,
        ">=": actual >= threshold,
        "==": actual == threshold,
        "!=": actual != threshold,
    }
    return ops.get(op, False)


# ===========================================================================
# WebhookAlerter
# ===========================================================================

_SEVERITY_COLOUR: dict[str, int] = {
    "info": 0x36A64F,      # green
    "warning": 0xFFA500,   # orange
    "critical": 0xFF0000,  # red
}

_SEVERITY_EMOJI: dict[str, str] = {
    "info": "ℹ️",
    "warning": "⚠️",
    "critical": "🚨",
}


class WebhookAlerter(BaseMembrane):
    """Sends alerts to Slack or Discord via an incoming webhook URL.

    HTTP calls are performed with ``httpx.AsyncClient`` when available;
    falls back to ``urllib.request`` for environments without httpx.
    """

    def __init__(
        self,
        webhook_url: str,
        *,
        platform: Literal["slack", "discord"] = "slack",
    ) -> None:
        super().__init__()
        self.webhook_url = webhook_url
        self.platform = platform

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    async def send(self, alert: Alert) -> bool:
        """Send an alert to the configured webhook.

        Returns True on HTTP 2xx, False on any error.
        """
        payload = (
            self._format_slack(alert)
            if self.platform == "slack"
            else self._format_discord(alert)
        )
        return await self._post(payload)

    # ------------------------------------------------------------------
    # Formatters
    # ------------------------------------------------------------------

    def _format_slack(self, alert: Alert) -> dict[str, Any]:
        """Return a Slack Block Kit payload for the given alert."""
        emoji = _SEVERITY_EMOJI.get(alert.severity, "🔔")
        colour_map = {"info": "good", "warning": "warning", "critical": "danger"}
        colour = colour_map.get(alert.severity, "warning")

        return {
            "attachments": [
                {
                    "color": colour,
                    "blocks": [
                        {
                            "type": "header",
                            "text": {
                                "type": "plain_text",
                                "text": f"{emoji} [{alert.severity.upper()}] {alert.name}",
                            },
                        },
                        {
                            "type": "section",
                            "text": {"type": "mrkdwn", "text": alert.message},
                        },
                        {
                            "type": "context",
                            "elements": [
                                {
                                    "type": "mrkdwn",
                                    "text": (
                                        f"Fired at: {alert.fired_at.strftime('%Y-%m-%dT%H:%M:%SZ')}"
                                        + (
                                            f" | Labels: {alert.labels}"
                                            if alert.labels
                                            else ""
                                        )
                                    ),
                                }
                            ],
                        },
                    ],
                }
            ]
        }

    def _format_discord(self, alert: Alert) -> dict[str, Any]:
        """Return a Discord embed payload for the given alert."""
        emoji = _SEVERITY_EMOJI.get(alert.severity, "🔔")
        colour = _SEVERITY_COLOUR.get(alert.severity, 0xFFA500)

        embed: dict[str, Any] = {
            "title": f"{emoji} [{alert.severity.upper()}] {alert.name}",
            "description": alert.message,
            "color": colour,
            "timestamp": alert.fired_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        if alert.labels:
            embed["fields"] = [
                {"name": k, "value": str(v), "inline": True}
                for k, v in alert.labels.items()
            ]

        return {"embeds": [embed]}

    # ------------------------------------------------------------------
    # HTTP dispatch
    # ------------------------------------------------------------------

    async def _post(self, payload: dict[str, Any]) -> bool:
        """POST *payload* as JSON to the webhook URL."""
        import json

        body = json.dumps(payload).encode("utf-8")

        if _HAS_HTTPX and _httpx is not None:
            try:
                async with _httpx.AsyncClient(timeout=10.0) as client:
                    resp = await client.post(
                        self.webhook_url,
                        content=body,
                        headers={"Content-Type": "application/json"},
                    )
                    return resp.is_success
            except OSError as exc:
                _log.warning("[WebhookAlerter] httpx send failed: %s", exc)
                return False
        else:
            # stdlib fallback
            import urllib.request

            try:
                req = urllib.request.Request(
                    self.webhook_url,
                    data=body,
                    headers={"Content-Type": "application/json"},
                )
                with urllib.request.urlopen(req, timeout=10) as resp:
                    return 200 <= resp.status < 300
            except OSError as exc:
                _log.warning("[WebhookAlerter] urllib send failed: %s", exc)
                return False


# ===========================================================================
# AlertManager
# ===========================================================================


class AlertManager(BaseMembrane):
    """Evaluates alert rules against a metrics snapshot and dispatches alerts.

    Cooldowns are tracked in-memory; re-starting the process resets them.
    """

    def __init__(
        self,
        rules: Sequence[AlertRule],
        alerters: Sequence[WebhookAlerter],
    ) -> None:
        super().__init__()
        self._rules = list(rules)
        self._alerters = list(alerters)
        # name -> last fired monotonic timestamp
        self._last_fired: dict[str, float] = {}

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    async def evaluate(self, metrics: dict[str, float]) -> list[Alert]:
        """Evaluate all rules against *metrics*. Fires matching non-cooled alerts.

        Returns the list of Alert objects that were fired.
        """
        fired: list[Alert] = []
        for rule in self._rules:
            if not _evaluate_condition(rule.condition, metrics):
                continue
            if self.is_in_cooldown(rule.name):
                continue
            # Format message with metric values where possible
            try:
                msg = rule.message.format(**dict(metrics.items()))
            except (KeyError, ValueError):
                msg = rule.message

            alert = Alert(
                name=rule.name,
                severity=rule.severity,
                message=msg,
            )
            await self.fire(alert)
            fired.append(alert)
        return fired

    async def fire(self, alert: Alert) -> None:
        """Fire an alert: record cooldown and dispatch to all alerters."""
        self._last_fired[alert.name] = time.monotonic()
        for alerter in self._alerters:
            try:
                await alerter.send(alert)
            except Exception as exc:  # noqa: BLE001
                _log.warning("[AlertManager] Alerter send failed: %s", exc)

    def is_in_cooldown(self, alert_name: str) -> bool:
        """Return True if *alert_name* was fired within its cooldown window."""
        last = self._last_fired.get(alert_name)
        if last is None:
            return False
        # Find the rule to get its cooldown
        for rule in self._rules:
            if rule.name == alert_name:
                elapsed = time.monotonic() - last
                return elapsed < rule.cooldown_seconds
        # Unknown rule — not in cooldown
        return False


# ===========================================================================
# Config loader
# ===========================================================================

_VALID_SEVERITIES = {"info", "warning", "critical"}


def load_alert_rules(config_path: str) -> list[AlertRule]:
    """Load alert rules from a YAML file.

    The YAML must have a top-level ``alerts`` key with a list of rule dicts.
    Each rule dict must have: ``name``, ``condition``, ``severity``.
    Optional: ``message``, ``cooldown_seconds``.

    Raises:
        ImportError: if PyYAML is not installed.
        FileNotFoundError: if *config_path* does not exist.
        ValueError: if a rule has an invalid severity.
    """
    if not _HAS_YAML or _yaml is None:
        raise ImportError("PyYAML is required for load_alert_rules. Install with: pip install pyyaml")

    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Alert config not found: {config_path}")

    data = _yaml.safe_load(path.read_text(encoding="utf-8"))
    raw_rules: list[dict[str, Any]] = data.get("alerts", [])

    rules: list[AlertRule] = []
    for raw in raw_rules:
        severity = raw.get("severity", "warning")
        if severity not in _VALID_SEVERITIES:
            raise ValueError(f"Invalid severity {severity!r} in rule {raw.get('name')!r}")
        rules.append(
            AlertRule(
                name=raw["name"],
                condition=raw["condition"],
                severity=severity,  # type: ignore[arg-type]
                message=raw.get("message", ""),
                cooldown_seconds=int(raw.get("cooldown_seconds", 300)),
            )
        )
    return rules
