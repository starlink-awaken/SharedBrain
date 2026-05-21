from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: bos_daemon/AGENTS.md
Layer: L3
Summary: Thread-safe Prometheus text format metrics collector for B-OS Daemon (M3/WS-H).
---

Prometheus-format metrics for B-OS Daemon.

Exposes a MetricsCollector that supports inc/set/observe operations and
renders output in the official Prometheus exposition format (text 0.0.4).
A process-global singleton is provided via get_metrics_collector().
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# MetricsCollector ≡ Module
# 内涵 ≝ {MetricsCollector}
# 外延 ≝ {e | e ∈ Bos_daemon ∧ implements(e, MetricsCollector)}
# 功能 ⊢ {Inc, Set, Observe, Render_Prometheus}
# =============================================================================

import logging
import json
import sqlite3
import time
from collections import defaultdict
from collections.abc import Mapping
from pathlib import Path
from threading import Lock

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Metric metadata registry: name -> (type, help_text)
# ---------------------------------------------------------------------------

_METRIC_META: dict[str, tuple[str, str]] = {
    # ── Daemon internals ──────────────────────────────────────────────────────
    "bos_daemon_uptime_seconds": ("gauge", "Daemon uptime in seconds"),
    "bos_workers_active": ("gauge", "Number of currently active workers"),
    "bos_workers_total": ("counter", "Total workers ever started"),
    "bos_tasks_total": ("counter", "Total tasks by status"),
    # ── Economy / EU budget ───────────────────────────────────────────────────
    "bos_eu_balance": ("gauge", "Current EU token balance"),
    "bos_eu_spent_total": ("counter", "Total EU tokens spent"),
    "bos_eu_budget_remaining": ("gauge", "Remaining EU token budget per agent"),
    # ── HTTP / RPC ────────────────────────────────────────────────────────────
    "bos_http_requests_total": ("counter", "HTTP requests by method/path/status_code"),
    "bos_http_request_duration_seconds": ("gauge", "HTTP request duration in seconds by path"),
    # ── MCP ───────────────────────────────────────────────────────────────────
    "bos_mcp_calls_total": ("counter", "MCP tool invocations by tool name"),
    # ── Database / SQLite ─────────────────────────────────────────────────────
    "bos_db_query_duration_seconds": ("gauge", "Last database query duration by operation"),
    "bos_sqlite_lock_wait_seconds_total": (
        "counter",
        "Total seconds spent waiting for SQLite locks",
    ),
    "bos_sqlite_wal_size_bytes": ("gauge", "SQLite WAL file size in bytes"),
    # ── Health / status ───────────────────────────────────────────────────────
    "bos_health_status": ("gauge", "BOS health status: 0=healthy 1=degraded 2=critical"),
    "bos_event_stream_listeners": ("gauge", "Active SSE event stream listeners"),
    "bos_event_stream_pending_events": ("gauge", "Queued SSE events across listeners"),
    "bos_event_stream_max_queue_depth": ("gauge", "Deepest SSE listener backlog in events"),
    "bos_event_stream_max_queue_fill_ratio": (
        "gauge",
        "Largest SSE listener queue fill ratio",
    ),
    "bos_event_stream_saturated_listeners": (
        "gauge",
        "SSE listeners currently at queue capacity",
    ),
    "bos_event_stream_dropped_events_total": (
        "counter",
        "Total SSE event deliveries dropped because listener queues were full",
    ),
    # ── Agent tasks ───────────────────────────────────────────────────────────
    "bos_agent_task_duration_seconds": ("gauge", "Current agent task running duration in seconds"),
    "bos_agent_task_failure_total": ("counter", "Total agent task failures by task_type"),
    # ── D-Monitoring / Alerts ─────────────────────────────────────────────────
    "bos_alert_count": ("gauge", "Current number of active alerts by severity"),
    "bos_alert_escalation_total": ("counter", "Total alert escalations by severity"),
    "bos_slo_violation_total": ("counter", "Total SLO violations by endpoint"),
    # ── Governance / control-plane observability ───────────────────────────────
    "bos_control_plane_gate_decisions_total": (
        "counter",
        "Total control-plane gate decisions by outcome",
    ),
    "bos_control_plane_governance_blocks_total": (
        "counter",
        "Total control-plane governance blocks by block type",
    ),
    "bos_control_plane_queue_depth": (
        "gauge",
        "Current queued control-plane proposals",
    ),
    "bos_control_plane_queue_latency_seconds": (
        "gauge",
        "Oldest queued control-plane proposal age in seconds",
    ),
    "bos_control_plane_retries_total": (
        "gauge",
        "Total recorded control-plane retry attempts",
    ),
    "bos_control_plane_dead_letters_total": (
        "gauge",
        "Total control-plane dead-letter records",
    ),
    "bos_control_plane_failure_class_total": (
        "gauge",
        "Control-plane dead-letter counts by failure class",
    ),
    "bos_control_plane_block_rate": (
        "gauge",
        "Fraction of gate decisions blocked by governance controls",
    ),
    "bos_control_plane_approval_submissions_total": (
        "counter",
        "Total approval submissions by outcome",
    ),
    "bos_control_plane_approval_latency_seconds": (
        "gauge",
        "Latest approval decision latency in seconds by outcome",
    ),
    "bos_control_plane_continuity_signals_total": (
        "counter",
        "Total continuity-related control-plane signals by stage",
    ),
    "bos_control_plane_dispatch_total": (
        "counter",
        "Total control-plane dispatch attempts by path and outcome",
    ),
    # ── Process (standard Prometheus process metrics) ─────────────────────────
    "process_resident_memory_bytes": ("gauge", "Process resident memory (RSS) in bytes"),
    "process_start_time_seconds": ("gauge", "Process start time in seconds since Unix epoch"),
}


def _labels_key(labels: dict[str, str] | None) -> str:
    """Stable string key for a label set (sorted by label name)."""
    if not labels:
        return ""
    return json.dumps(labels, sort_keys=True, separators=(",", ":"))


def _parse_labels_key(key: str) -> dict[str, str]:
    """Parse a stored label key, supporting both JSON and legacy comma formats."""
    if not key:
        return {}
    try:
        decoded = json.loads(key)
    except json.JSONDecodeError:
        kv: dict[str, str] = {}
        for part in key.split(","):
            if "=" in part:
                k, v = part.split("=", 1)
                kv[k] = v.strip('"')
        return kv
    if not isinstance(decoded, dict):
        return {}
    return {str(k): str(v) for k, v in decoded.items()}


def _labels_str(labels: dict[str, str] | None) -> str:
    """Prometheus label string including braces, e.g. ``{method="GET",path="/"}``."""
    if not labels:
        return ""
    inner = ",".join(f'{k}="{v}"' for k, v in sorted(labels.items()))
    return f"{{{inner}}}"


class MetricsCollector:
    """Thread-safe Prometheus text format metrics collector.

    Supports three operations:
    - ``inc``     — increment a counter (or gauge) by *value* (default 1.0)
    - ``set``     — set a gauge to an exact *value*
    - ``observe`` — record a single histogram/summary observation (stored as
                    most-recent value per label set for simplicity)

    All operations are safe to call from multiple threads concurrently.
    """

    def __init__(self) -> None:
        self._lock = Lock()
        # counters: name -> {label_key -> float}
        self._counters: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
        # gauges: name -> {label_key -> float}
        self._gauges: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
        # observations (summary/histogram): name -> {label_key -> float}
        self._observations: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
        # map label_key -> original labels dict (for rendering)
        self._label_maps: dict[str, dict[str, dict[str, str]]] = defaultdict(dict)
        self._start_time: float = time.monotonic()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def inc(
        self,
        name: str,
        labels: dict[str, str] | None = None,
        value: float = 1.0,
    ) -> None:
        """Increment a counter (or gauge treated as counter) by *value*."""
        key = _labels_key(labels)
        with self._lock:
            self._counters[name][key] += value
            if labels and key not in self._label_maps[name]:
                self._label_maps[name][key] = labels

    def set(
        self,
        name: str,
        value: float,
        labels: dict[str, str] | None = None,
    ) -> None:
        """Set a gauge to *value*."""
        key = _labels_key(labels)
        with self._lock:
            self._gauges[name][key] = value
            if labels and key not in self._label_maps[name]:
                self._label_maps[name][key] = labels

    def observe(
        self,
        name: str,
        value: float,
        labels: dict[str, str] | None = None,
    ) -> None:
        """Record an observation (most-recent value stored per label set)."""
        key = _labels_key(labels)
        with self._lock:
            self._observations[name][key] = value
            if labels and key not in self._label_maps[name]:
                self._label_maps[name][key] = labels

    def reset_counters(self) -> None:
        """Zero all counter values (useful between test runs)."""
        with self._lock:
            self._counters.clear()
            self._label_maps.clear()

    def sync_labeled_gauge(
        self,
        name: str,
        label_name: str,
        values: Mapping[str, float],
    ) -> None:
        """Set gauge values for ``label_name`` and zero missing labels to prevent drift."""
        incoming: dict[str, float] = {str(label): float(value) for label, value in values.items()}
        with self._lock:
            existing_labels: set[str] = set()
            for key in self._gauges.get(name, {}):
                label_value = self._extract_label_value(name, key, label_name)
                if label_value is not None:
                    existing_labels.add(label_value)

            for label_value, value in incoming.items():
                labels = {label_name: label_value}
                key = _labels_key(labels)
                self._gauges[name][key] = value
                self._label_maps[name][key] = labels

            for stale_label in existing_labels - set(incoming):
                labels = {label_name: stale_label}
                key = _labels_key(labels)
                self._gauges[name][key] = 0.0
                self._label_maps[name][key] = labels

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def render_prometheus(self) -> str:
        """Return the full Prometheus text exposition (format 0.0.4)."""
        lines: list[str] = []

        with self._lock:
            # Built-in: uptime gauge
            uptime_val = time.monotonic() - self._start_time
            self._gauges["bos_daemon_uptime_seconds"][""] = uptime_val

            # Built-in: process memory (RSS) — portable via /proc or os fallback
            try:
                rss_bytes: float = 0.0
                try:
                    with open("/proc/self/status") as _f:
                        for _line in _f:
                            if _line.startswith("VmRSS:"):
                                rss_bytes = float(_line.split()[1]) * 1024
                                break
                except OSError:
                    import resource as _resource

                    rss_bytes = float(_resource.getrusage(_resource.RUSAGE_SELF).ru_maxrss)
                self._gauges["process_resident_memory_bytes"][""] = rss_bytes
            except (OSError, ImportError, ValueError, TypeError, KeyError, AttributeError):
                pass

            # Built-in: process start time (wall-clock epoch of daemon start)
            try:
                _boot_epoch = time.time() - (time.monotonic() - self._start_time)
                self._gauges["process_start_time_seconds"][""] = _boot_epoch
            except (KeyError, AttributeError):
                pass

            # Collect all metric names we know about
            all_names: set[str] = (
                set(self._counters)
                | set(self._gauges)
                | set(self._observations)
                | set(_METRIC_META)
            )

            for name in sorted(all_names):
                meta = _METRIC_META.get(name)
                if meta:
                    m_type, m_help = meta
                else:
                    # Infer type from which store contains it
                    if name in self._counters:
                        m_type = "counter"
                    elif name in self._observations:
                        m_type = "gauge"
                    else:
                        m_type = "gauge"
                    m_help = name.replace("_", " ")

                lines.append(f"# HELP {name} {m_help}")
                lines.append(f"# TYPE {name} {m_type}")

                # Emit values from the appropriate store
                if m_type == "counter" and name in self._counters:
                    for key, val in sorted(self._counters[name].items()):
                        label_str = self._resolve_label_str(name, key)
                        lines.append(f"{name}{label_str} {val:.6g}")
                elif name in self._gauges:
                    for key, val in sorted(self._gauges[name].items()):
                        label_str = self._resolve_label_str(name, key)
                        lines.append(f"{name}{label_str} {val:.6g}")
                elif name in self._observations:
                    for key, val in sorted(self._observations[name].items()):
                        label_str = self._resolve_label_str(name, key)
                        lines.append(f"{name}{label_str} {val:.6g}")
                else:
                    # Emit zero if metric has metadata but no recorded value
                    lines.append(f"{name} 0")

        lines.append("")  # trailing newline
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Snapshot helpers (for MCP get_metrics_snapshot)
    # ------------------------------------------------------------------

    def get_value(self, name: str, labels: dict[str, str] | None = None) -> float:
        """Return the current value of a metric (0.0 if not set)."""
        key = _labels_key(labels)
        with self._lock:
            if name in self._gauges and key in self._gauges[name]:
                return self._gauges[name][key]
            if name in self._counters and key in self._counters[name]:
                return self._counters[name][key]
            if name in self._observations and key in self._observations[name]:
                return self._observations[name][key]
        return 0.0

    def get_counter_sum(self, name: str) -> float:
        """Return the sum across all label sets for a counter."""
        with self._lock:
            return sum(self._counters.get(name, {}).values())

    # ------------------------------------------------------------------
    # SQLite persistence
    # ------------------------------------------------------------------

    def persist(self, db_path: str | Path) -> None:
        """Snapshot current metrics to a SQLite database.

        Thread-safe, streaming counters only (gauges are re-built on
        every daemon start and don't need persistence).
        """
        data: list[tuple[str, str, float]] = []
        with self._lock:
            for name, by_key in self._counters.items():
                for key, val in by_key.items():
                    data.append((name, key, val))

        if not data:
            return

        path = Path(db_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with sqlite3.connect(str(path), timeout=2.0) as conn:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS metric_snapshots ("
                    "  name TEXT, label_key TEXT, value REAL, "
                    "  updated_at TEXT DEFAULT (datetime('now'))"
                    ")"
                )
                conn.executemany(
                    "INSERT OR REPLACE INTO metric_snapshots (name, label_key, value) "
                    "VALUES (?, ?, ?)",
                    data,
                )
                conn.commit()
        except sqlite3.Error as exc:
            _log.warning("Metrics persist failed: %s", exc)

    def restore(self, db_path: str | Path) -> int:
        """Load previously persisted counters from SQLite.

        Returns the number of metric rows restored.
        """
        path = Path(db_path)
        if not path.exists():
            return 0

        count = 0
        try:
            with sqlite3.connect(str(path), timeout=2.0) as conn:
                rows = conn.execute(
                    "SELECT name, label_key, value FROM metric_snapshots"
                ).fetchall()
            with self._lock:
                for name, label_key, value in rows:
                    self._counters[name][label_key] = value
                    parsed_labels = _parse_labels_key(label_key)
                    if parsed_labels:
                        self._label_maps[name][label_key] = parsed_labels
            count = len(rows)
        except sqlite3.Error as exc:
            _log.warning("Metrics restore failed: %s", exc)
        return count

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _resolve_label_str(self, name: str, key: str) -> str:
        """Reconstruct a Prometheus label string from internal key."""
        if not key:
            return ""
        stored = self._label_maps[name].get(key)
        if stored:
            return _labels_str(stored)
        kv = _parse_labels_key(key)
        return _labels_str(kv) if kv else ""

    def _extract_label_value(self, name: str, key: str, label_name: str) -> str | None:
        """Return ``label_name`` value from an internal label key, if present."""
        stored = self._label_maps[name].get(key)
        if stored and label_name in stored:
            return str(stored[label_name])
        return _parse_labels_key(key).get(label_name)


# ---------------------------------------------------------------------------
# Global singleton
# ---------------------------------------------------------------------------

_collector: MetricsCollector = MetricsCollector()


def get_metrics_collector() -> MetricsCollector:
    """Return the process-global MetricsCollector singleton."""
    return _collector
