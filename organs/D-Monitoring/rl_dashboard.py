"""RL optimization statistics dashboard."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from organs.D_Execution.organs.rl_optimizer import QLearningAgent


class RLDashboard:
    """Collects RL statistics and produces formatted reports."""

    def __init__(self, agent: QLearningAgent):
        self._agent = agent

    def q_table_summary(self, max_states: int = 10) -> list[dict]:
        """Return top states by max Q-value."""
        rows = []
        for state, q_vals in list(self._agent._q.items())[:max_states]:
            best_action = max(q_vals, key=q_vals.__getitem__)
            rows.append(
                {
                    "state": str(state),
                    "best_action": best_action,
                    "best_q": round(q_vals[best_action], 4),
                    "worst_q": round(min(q_vals.values()), 4),
                }
            )
        return sorted(rows, key=lambda r: -r["best_q"])

    def format_report(self) -> str:
        stats = self._agent.stats()
        summary = self.q_table_summary(5)
        lines = [
            "=== RL Optimization Dashboard ===",
            f"Steps: {stats['steps']}",
            f"Epsilon (exploration): {stats['epsilon']:.4f}",
            f"States discovered: {stats['num_states']}",
            "",
            "Top States by Best Q-Value:",
        ]
        for row in summary:
            lines.append(
                f"  {row['state'][:40]:40s} → {row['best_action'][:20]:20s}  Q={row['best_q']:.3f}"
            )
        return "\n".join(lines)
