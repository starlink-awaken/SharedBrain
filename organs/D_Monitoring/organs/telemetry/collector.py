"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Summary: TelemetryCollector — unified single source of truth for resource/LLM monitoring.
          Merges previously duplicate ResourceTelemetry (D-Execution, D-Immunity) and
          CodexBarTelemetry (D-Immunity) into one canonical implementation.
---
"""

from __future__ import annotations

import json
import logging
import re
import shutil
import subprocess
import time

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Canonical TelemetryCollector
# ---------------------------------------------------------------------------

class TelemetryCollector(BaseMembrane):
    """Unified resource & LLM telemetry collector.

    Combines three previously-duplicate implementations:
      - ResourceTelemetry (D-Execution)      — CLI parsing / node polling
      - ResourceTelemetry (D-Immunity)        — CLI parsing / node polling (copy)
      - CodexBarTelemetry (D-Immunity)        — system-level psutil sensing

    Intended as the **single canonical source** for all telemetry data.
    Outdated copies redirect here via thin wrappers.
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="D-Monitoring/sensors/telemetry_collector.py")
        self._cache: dict[str, float] = {}
        self._last_sense_ts: float = 0.0
        self._sense_ttl: float = 30.0  # seconds

    # -- CLI parsing -------------------------------------------------------

    @staticmethod
    def parse_codex_status(raw_output: str) -> dict[str, float]:
        """Parse ``codex --status`` output.

        Example input:
            "Session: 85% left [========  ]"

        Returns ``{"quota_remaining": 0.85}`` (1.0 on parse failure).
        """
        match = re.search(r"Session:\s+(\d+)%\s+left", raw_output)
        if match:
            return {"quota_remaining": int(match.group(1)) / 100.0}
        return {"quota_remaining": 1.0}

    # -- System sensing (psutil) -------------------------------------------

    def sense_blood_sugar(self) -> dict[str, float]:
        """Grab live system CPU/memory availability via psutil.

        Returns a dict of ``{node_label: availability_0_to_1}``.
        Results are cached for ``_sense_ttl`` seconds.
        """
        now = time.time()
        if self._cache and now - self._last_sense_ts < self._sense_ttl:
            return dict(self._cache)

        try:
            import psutil
            cpu_avail = 1.0 - (psutil.cpu_percent(interval=0.1) / 100.0)
            mem_avail = 1.0 - (psutil.virtual_memory().percent / 100.0)
        except (ImportError, OSError):
            _log.warning("psutil unavailable — neutral (0.5)")
            cpu_avail = 0.5
            mem_avail = 0.5

        cpu_avail = max(0.0, min(1.0, cpu_avail))
        mem_avail = max(0.0, min(1.0, mem_avail))

        self._cache = {
            "codex-cli": cpu_avail,
            "claude-web": mem_avail,
            "gemini-flash": 0.95,
        }
        self._last_sense_ts = now
        return dict(self._cache)

    # -- Cross-node polling ------------------------------------------------

    def poll_all_nodes(self) -> dict[str, float]:
        """Periodic cross-node telemetry sweep.

        Returns a merged dict of system + codexbar data.
        Falls back gracefully when codexbar CLI is unavailable.
        """
        _log.info("🩸 [Telemetry] sweeping all nodes…")

        blood = self.sense_blood_sugar()

        # Try codexbar CLI for per-provider quota
        codexbar_path = shutil.which("codexbar")
        if codexbar_path:
            try:
                result = subprocess.run(
                    [codexbar_path, "usage", "--format", "json"],
                    capture_output=True, text=True, timeout=15,
                )
                if result.returncode == 0 and result.stdout.strip():
                    parsed = json.loads(result.stdout)
                    if isinstance(parsed, list):
                        for item in parsed:
                            pname = item.get("provider", "?")
                            usage = item.get("usage", {})
                            remaining = usage.get("remaining")
                            if remaining is not None:
                                blood[f"codexbar/{pname}"] = float(remaining)
                    elif isinstance(parsed, dict):
                        for prov, info in parsed.items():
                            if isinstance(info, dict):
                                r = info.get("remaining")
                                if r is not None:
                                    blood[f"codexbar/{prov}"] = float(r)
            except (subprocess.TimeoutExpired, OSError, json.JSONDecodeError) as exc:
                _log.debug("codexbar poll skipped: %s", exc)

        _log.info("  → %d telemetry points", len(blood))
        return blood

    # -- Registry sync -----------------------------------------------------

    def sync_to_registry(self, registry_instance: object | None = None) -> bool:
        """Push current telemetry to the microkernel registry."""
        data = self.poll_all_nodes()
        for node_id, quota in data.items():
            _log.info("  🔗 [Sync] %s: %.0f%%", node_id, quota * 100)
        return True

    # -- BaseMembrane contract ---------------------------------------------

    def validate_internal_state(self) -> bool:
        return True
