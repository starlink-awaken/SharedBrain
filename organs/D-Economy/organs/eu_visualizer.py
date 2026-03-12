"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Authority: organs/D-Economy/AGENTS.md
Layer: L3
Summary: ASCII sparkline and trend charts for EU balance visualization.
Tags:
  - eu
  - visualization
  - tui
  - sparkline
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# EU_Visualizer ≡ Chart_Generator
# 内涵 ≝ {Sparkline, TrendPanel, RateOfChange, FormatBalance}
# 外延 ≝ {e | e ∈ D-Economy ∧ visualizes(e, EU_Balance)}
# 功能 ⊢ {Sparkline, TrendPanel, Rate, Format}
# =============================================================================


try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
    except ImportError:
        BaseMembrane = object  # type: ignore[misc,assignment]


class EUVisualizer(BaseMembrane):
    """ASCII sparkline and trend charts for EU balance visualization."""

    SPARK_CHARS = " ▁▂▃▄▅▆▇█"

    def __init__(self) -> None:
        super().__init__(metadata_path="D-Economy/organs/eu_visualizer.py")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def sparkline(self, values: list[float], width: int = 20) -> str:
        """Return a fixed-width ASCII sparkline string.

        Examples
        --------
        >>> EUVisualizer().sparkline([1, 2, 3, 4, 5])
        '▁▂▃▄█'
        """
        if not values:
            return " " * width

        # Clamp to *width* most-recent data points
        data = values[-width:] if len(values) > width else values

        lo, hi = min(data), max(data)
        span = hi - lo

        chars: list[str] = []
        for v in data:
            if span == 0:
                idx = len(self.SPARK_CHARS) // 2  # middle char for flat data
            else:
                # Map [lo, hi] → [0, len-1]
                idx = round((v - lo) / span * (len(self.SPARK_CHARS) - 1))
            chars.append(self.SPARK_CHARS[idx])

        spark = "".join(chars)

        # Pad to requested width with leading spaces
        return spark.rjust(width)

    def trend_panel(self, history: list[float], *, label: str = "EU Balance") -> str:
        """Return a multi-line ASCII chart panel (4 lines tall).

        Each line shows one "band" of the value range, rendered with
        block characters so the chart grows upward.
        """
        if not history:
            return f"{label}\n{'─' * 24}\n(no data)\n"

        data = history[-40:]  # Keep last 40 samples for the panel
        lo, hi = min(data), max(data)
        span = hi - lo

        height = 4
        lines: list[str] = []

        for row in range(height - 1, -1, -1):
            # Threshold: values >= this level fill the row
            threshold = lo + (row / height) * (span if span else 1)
            row_chars: list[str] = []
            for v in data:
                row_chars.append("█" if v >= threshold else " ")
            lines.append("│" + "".join(row_chars) + "│")

        bar = "└" + "─" * len(data) + "┘"
        header = f"  {label}"
        return "\n".join([header, *lines, bar])

    def rate_of_change(self, values: list[float], window: int = 5) -> float:
        """Return the EU/minute consumption rate from the most-recent *window* points.

        Assumes one sample per minute.  Returns 0.0 when fewer than 2 points.
        """
        if len(values) < 2:
            return 0.0

        recent = values[-window:]
        if len(recent) < 2:
            return 0.0

        # Linear slope over the window (simple first-difference average)
        deltas = [recent[i + 1] - recent[i] for i in range(len(recent) - 1)]
        return sum(deltas) / len(deltas)

    def format_balance(self, balance: float, *, max_balance: float = 1000.0) -> str:
        """Return a Rich-markup colored balance string.

        Color rules
        -----------
        * > 50 % of max  → green
        * > 20 % of max  → yellow
        * ≤ 20 % of max  → red (critical)
        """
        pct = balance / max_balance if max_balance > 0 else 0.0

        if pct > 0.5:
            color = "green"
        elif pct > 0.2:
            color = "yellow"
        else:
            color = "red"

        return f"[{color}]{balance:.1f} EU[/{color}]"
