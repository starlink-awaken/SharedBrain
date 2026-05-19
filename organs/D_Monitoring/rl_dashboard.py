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
# Rl Dashboard ≡ Dashboard
# 内涵 ≝ {Rl, Dashboard}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, RlDashboard)}
# 功能 ⊢ {Rl_Dashboard, Init_Rl, Validate_Dashboard}
# =============================================================================

"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-15
Authority: 5
Keywords: [rl, dashboard, training, history, qlearning, m10c-2]
---

RLDashboard — RL optimization statistics dashboard with SQLite training history.

Connects RLDashboard to a real QLearningAgent and persists each learn() call
to SQLite for dashboard visualization and trend analysis.

Classes
-------
- :class:`RLTrainingHistory` — SQLite-backed per-step recorder.
- :class:`QLearningAgent` — Tabular Q-learning with epsilon-greedy exploration.
- :class:`RLDashboard` — Analytics dashboard wrapping an agent + history.
"""


import sqlite3
import threading
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass

# ---------------------------------------------------------------------------
# TrainingStep dataclass
# ---------------------------------------------------------------------------


@dataclass
class TrainingStep:
    """A single recorded learn() call."""

    step: int
    state: str
    action: str
    reward: float
    q_value: float
    epsilon: float
    timestamp: str


# ---------------------------------------------------------------------------
# SQLite DDL
# ---------------------------------------------------------------------------

_DDL = """
CREATE TABLE IF NOT EXISTS rl_training_steps (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    step        INTEGER NOT NULL,
    state       TEXT    NOT NULL,
    action      TEXT    NOT NULL,
    reward      REAL    NOT NULL,
    q_value     REAL    NOT NULL,
    epsilon     REAL    NOT NULL,
    timestamp   TEXT    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_rl_step ON rl_training_steps (step);
"""

_DEFAULT_DB_PATH = "data/db/organs/monitoring/rl_history.db"


# ---------------------------------------------------------------------------
# RLTrainingHistory
# ---------------------------------------------------------------------------


class RLTrainingHistory(BaseMembrane):
    """SQLite-backed training history for QLearningAgent.

    Records each learn() call for dashboard visualization.
    SQLite stored at ``data/db/organs/monitoring/rl_history.db`` by default.
    Thread-safe via :class:`threading.Lock`.
    """

    def __init__(self, db_path: str | None = None) -> None:
        super().__init__()
        self._db_path = db_path or _DEFAULT_DB_PATH
        Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._init_db()

    # ------------------------------------------------------------------
    # Bootstrap
    # ------------------------------------------------------------------

    def _init_db(self) -> None:
        with managed_connection(sqlite3.connect(self._db_path)) as conn:
            conn.executescript(_DDL)
            conn.commit()

    def _connect(self) -> object:
        conn = sqlite3.connect(self._db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return managed_connection(conn)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def record_step(
        self,
        step: int,
        state: str,
        action: str,
        reward: float,
        q_value: float,
        epsilon: float,
    ) -> TrainingStep:
        """Record a single training step and return the TrainingStep."""
        ts = datetime.now(tz=UTC).isoformat()
        with self._lock:
            with self._connect() as conn:
                conn.execute(
                    "INSERT INTO rl_training_steps "
                    "(step, state, action, reward, q_value, epsilon, timestamp) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (step, state, action, reward, q_value, epsilon, ts),
                )
                conn.commit()
        return TrainingStep(
            step=step,
            state=state,
            action=action,
            reward=reward,
            q_value=q_value,
            epsilon=epsilon,
            timestamp=ts,
        )

    def get_history(self, limit: int = 100) -> list[TrainingStep]:
        """Return the most recent *limit* training steps, oldest first."""
        with self._lock:
            with self._connect() as conn:
                rows = conn.execute(
                    "SELECT step, state, action, reward, q_value, epsilon, timestamp "
                    "FROM rl_training_steps ORDER BY id DESC LIMIT ?",
                    (limit,),
                ).fetchall()
        # Reverse so oldest comes first in the returned list
        return [
            TrainingStep(
                step=r["step"],
                state=r["state"],
                action=r["action"],
                reward=r["reward"],
                q_value=r["q_value"],
                epsilon=r["epsilon"],
                timestamp=r["timestamp"],
            )
            for r in reversed(rows)
        ]

    def get_stats(self) -> dict:
        """Return aggregate statistics.

        Returns:
            dict with keys: total_steps, avg_reward, best_reward, latest_epsilon
        """
        with self._lock:
            with self._connect() as conn:
                row = conn.execute(
                    "SELECT COUNT(*) as cnt, AVG(reward) as avg_r, "
                    "MAX(reward) as best_r FROM rl_training_steps"
                ).fetchone()
                latest = conn.execute(
                    "SELECT epsilon FROM rl_training_steps ORDER BY id DESC LIMIT 1"
                ).fetchone()
        return {
            "total_steps": row["cnt"] if row["cnt"] else 0,
            "avg_reward": round(row["avg_r"] or 0.0, 6),
            "best_reward": round(row["best_r"] or 0.0, 6),
            "latest_epsilon": round(latest["epsilon"] if latest else 0.0, 6),
        }

    def clear(self) -> None:
        """Delete all training history from the database."""
        with self._lock:
            with self._connect() as conn:
                conn.execute("DELETE FROM rl_training_steps")
                conn.commit()


# ---------------------------------------------------------------------------
# QLearningAgent
# ---------------------------------------------------------------------------


class QLearningAgent(BaseMembrane):
    """Simple Q-learning agent with tabular Q-table.

    Tracks learning rate (alpha), discount factor (gamma), and
    exploration rate (epsilon) for use with RLDashboard training loops.

    Supports optional history tracking via ``with_history_tracking()``.
    """

    def __init__(
        self,
        alpha: float = 0.1,
        gamma: float = 0.9,
        epsilon: float = 0.9,
        epsilon_decay: float = 0.995,
        epsilon_min: float = 0.01,
    ) -> None:
        super().__init__()
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.epsilon_min = epsilon_min
        self._q_table: dict[str, dict[str, float]] = {}
        self._step: int = 0
        self._history: RLTrainingHistory | None = None

    @classmethod
    def with_history_tracking(cls, history: RLTrainingHistory, **kwargs: float) -> QLearningAgent:
        """Create an agent that automatically records each update to *history*."""
        agent = cls(**kwargs)
        agent._history = history
        return agent

    def _q(self, state: str, action: str) -> float:
        return self._q_table.get(state, {}).get(action, 0.0)

    def update(
        self,
        state: str,
        action: str,
        reward: float,
        next_state: str,
        alpha: float | None = None,
    ) -> float:
        """Apply one Q-learning update and optionally record to history.

        Returns the new Q-value for (state, action).
        """
        a = alpha if alpha is not None else self.alpha
        current_q = self._q(state, action)
        max_next_q = max(self._q_table.get(next_state, {"_": 0.0}).values())
        new_q = current_q + a * (reward + self.gamma * max_next_q - current_q)
        self._q_table.setdefault(state, {})[action] = new_q

        # Decay epsilon
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)
        self._step += 1

        # Record to history if attached
        if self._history is not None:
            self._history.record_step(
                step=self._step,
                state=state,
                action=action,
                reward=reward,
                q_value=new_q,
                epsilon=self.epsilon,
            )
        return new_q

    def best_action(self, state: str) -> str | None:
        """Return the greedy best action for *state*, or None if unseen."""
        actions = self._q_table.get(state)
        if not actions:
            return None
        return max(actions, key=lambda a: actions[a])

    def q_table_size(self) -> int:
        """Number of (state, action) pairs in the Q-table."""
        return sum(len(v) for v in self._q_table.values())

    def stats(self) -> dict:
        """Return agent statistics for dashboard rendering."""
        return {
            "epsilon": self.epsilon,
            "q_table_size": self.q_table_size(),
            "exploring": self.epsilon > self.epsilon_min,
        }


# ---------------------------------------------------------------------------
# RLDashboard
# ---------------------------------------------------------------------------


class RLDashboard(BaseMembrane):
    """RL optimization statistics dashboard with training history.

    Wraps a :class:`QLearningAgent` and an optional :class:`RLTrainingHistory`
    to provide rich analytics for terminal display and programmatic access.
    """

    def __init__(
        self,
        agent: QLearningAgent,
        history: RLTrainingHistory | None = None,
    ) -> None:
        super().__init__()
        self._agent = agent
        self._history = history or RLTrainingHistory()

    # ------------------------------------------------------------------
    # Backward-compatible method (kept exactly)
    # ------------------------------------------------------------------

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

    # ------------------------------------------------------------------
    # New analytics
    # ------------------------------------------------------------------

    def training_stats(self) -> dict:
        """Return comprehensive training statistics from history.

        Returns:
            dict with keys: total_steps, avg_reward, best_reward,
            latest_epsilon, q_table_size
        """
        stats = self._history.get_stats()
        agent_stats = self._agent.stats()
        return {
            "total_steps": stats["total_steps"],
            "avg_reward": stats["avg_reward"],
            "best_reward": stats["best_reward"],
            "latest_epsilon": stats["latest_epsilon"],
            "q_table_size": agent_stats["num_states"],
        }

    def reward_trend(self, window: int = 10) -> list[float]:
        """Return rolling average rewards over the last N*window steps.

        Each element is the mean reward of a ``window``-sized block,
        with the most-recent block last.
        """
        history = self._history.get_history(limit=window * 10)
        if not history:
            return []
        rewards = [s.reward for s in history]
        trend: list[float] = []
        for i in range(0, len(rewards), window):
            chunk = rewards[i : i + window]
            trend.append(round(sum(chunk) / len(chunk), 4))
        return trend

    def top_actions(self, n: int = 5) -> list[dict]:
        """Return top N most-chosen actions with counts, sorted descending."""
        history = self._history.get_history(limit=10_000)
        counter: Counter[str] = Counter(s.action for s in history)
        return [{"action": action, "count": count} for action, count in counter.most_common(n)]

    def render_text(self) -> str:
        """Render dashboard as text for terminal display."""
        agent_stats = self._agent.stats()
        t_stats = self.training_stats()
        trend = self.reward_trend()
        top = self.top_actions()
        summary = self.q_table_summary(5)

        lines = [
            "╔══════════════════════════════════════════════════╗",
            "║         RL Optimization Dashboard  (M10C-2)      ║",
            "╚══════════════════════════════════════════════════╝",
            "",
            "── Agent Stats ─────────────────────────────────────",
            f"  Steps: {agent_stats['steps']}",
            f"  States discovered: {agent_stats['num_states']}",
            f"  Actions:           {agent_stats['num_actions']}",
            f"  Epsilon (exploration): {agent_stats['epsilon']:.6f}",
            "",
            "── Training History ────────────────────────────────",
            f"  Total recorded:    {t_stats['total_steps']}",
            f"  Avg reward:        {t_stats['avg_reward']:.4f}",
            f"  Best reward:       {t_stats['best_reward']:.4f}",
            f"  Latest epsilon:    {t_stats['latest_epsilon']:.6f}",
            "",
        ]

        if trend:
            trend_str = "  " + "  ".join(f"{v:+.3f}" for v in trend[-8:])
            lines += ["── Reward Trend (rolling avg) ──────────────────────", trend_str, ""]

        if top:
            lines.append("── Top Actions ─────────────────────────────────────")
            for item in top:
                lines.append(f"  {item['action'][:30]:30s}  ×{item['count']}")
            lines.append("")

        if summary:
            lines.append("── Top Q-Table States ──────────────────────────────")
            for row in summary:
                lines.append(
                    f"  {row['state'][:35]:35s} → {row['best_action'][:18]:18s}  Q={row['best_q']:.3f}"
                )

        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Legacy compatibility
    # ------------------------------------------------------------------

    def format_report(self) -> str:
        """Alias for render_text() — preserved for backward compatibility."""
        return self.render_text()
