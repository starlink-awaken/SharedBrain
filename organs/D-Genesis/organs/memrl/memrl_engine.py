from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Memrl Engine ≡ Engine
# 内涵 ≝ {Memrl, Engine}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, MemrlEngine)}
# 功能 ⊢ {Memrl_Engine, Init_Memrl, Validate_Engine}
# =============================================================================

"""
---
Type: Module
Status: Active
Layer: D-Genesis / MEMRL
Summary: Memory-Reinforced Learning engine using Q-Learning for agent strategy optimization
---
MEMRL Q-Learning Engine

Implements tabular Q-Learning to let agents learn which strategies yield best outcomes.

Usage::

    engine = MEMRLEngine()
    engine.observe(state="task_complex", action="use_llm", reward=1.0,
                   next_state="task_done")
    engine.learn()
    action = engine.select_action("task_complex")
"""

import json
import logging
import random
import sqlite3
import threading
import time
from collections import deque
from dataclasses import dataclass
from pathlib import Path

from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

_log = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    BaseMembrane = object  # type: ignore[misc,assignment]

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
DEFAULT_ALPHA = 0.1       # learning rate
DEFAULT_GAMMA = 0.9       # discount factor
DEFAULT_EPSILON = 0.1     # exploration rate
REPLAY_BUFFER_MAXLEN = 10_000

@dataclass
class Transition:
    state: str
    action: str
    reward: float
    next_state: str
    done: bool = False

class MEMRLEngine(BaseMembrane if BaseMembrane is not object else object):
    """Tabular Q-Learning with experience replay and SQLite persistence."""

    def __init__(
        self,
        alpha: float = DEFAULT_ALPHA,
        gamma: float = DEFAULT_GAMMA,
        epsilon: float = DEFAULT_EPSILON,
        db_path: str | None = None,
    ) -> None:
        if BaseMembrane is not object:
            super().__init__(metadata_path="organs/D-Genesis/organs/memrl/memrl_engine.py")
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self._q: dict[str, dict[str, float]] = {}  # state → {action → q_value}
        self._replay_buffer: deque[Transition] = deque(maxlen=REPLAY_BUFFER_MAXLEN)
        self._lock = threading.Lock()

        if db_path is None:
            db_path = str(ProjectPaths.get_db_path("genesis", "memrl.db"))
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._db_path = db_path
        self._init_db()
        self._load_from_db()

    # ------------------------------------------------------------------
    # Core API
    # ------------------------------------------------------------------

    def observe(
        self,
        state: str,
        action: str,
        reward: float,
        next_state: str,
        done: bool = False,
    ) -> None:
        """Record a transition to the replay buffer and persist."""
        t = Transition(state=state, action=action, reward=reward,
                       next_state=next_state, done=done)
        with self._lock:
            self._replay_buffer.append(t)
            self._persist_transition(t)
        _log.debug("MEMRL observe: s=%s a=%s r=%.3f", state, action, reward)

    def learn(self, batch_size: int = 32) -> float:
        """Sample a mini-batch from replay buffer and apply Q update.

        Returns mean absolute TD error over batch.
        """
        with self._lock:
            buf = list(self._replay_buffer)
        if not buf:
            return 0.0

        batch = random.sample(buf, min(batch_size, len(buf)))
        td_errors = []

        with self._lock:
            for t in batch:
                q_sa = self._get_q(t.state, t.action)
                if t.done:
                    target = t.reward
                else:
                    max_q_next = max(self._q.get(t.next_state, {}).values(), default=0.0)
                    target = t.reward + self.gamma * max_q_next
                td_error = target - q_sa
                new_q = q_sa + self.alpha * td_error
                self._set_q(t.state, t.action, new_q)
                td_errors.append(abs(td_error))

        mean_td = sum(td_errors) / len(td_errors)
        _log.debug("MEMRL learn: batch=%d mean_td=%.4f", len(batch), mean_td)
        return mean_td

    def select_action(
        self,
        state: str,
        known_actions: list[str] | None = None,
        epsilon: float | None = None,
    ) -> str:
        """Epsilon-greedy action selection."""
        eps = epsilon if epsilon is not None else self.epsilon
        with self._lock:
            q_state = self._q.get(state, {})
            candidates = known_actions or list(q_state.keys())

        if not candidates:
            return "default"

        if random.random() < eps:
            return random.choice(candidates)
        # Greedy: pick action with max Q
        return max(candidates, key=lambda a: q_state.get(a, 0.0))

    def reward_from_receipt(self, receipt: dict) -> float:
        """Map an ISynapseWorker Receipt to a scalar reward signal."""
        status = receipt.get("status", "")
        eu_used = float(receipt.get("eu_used", 0))
        eu_budget = float(receipt.get("eu_budget", 100))

        if status in ("success", "ok"):
            base = 1.0
        elif status == "timeout":
            return -0.5
        else:
            return -1.0

        # EU efficiency bonus: 0.0–0.5 based on budget utilisation
        utilisation = eu_used / eu_budget if eu_budget > 0 else 1.0
        efficiency_bonus = 0.5 * max(0.0, 1.0 - utilisation)
        return base + efficiency_bonus

    def q_table_snapshot(self) -> dict[str, dict[str, float]]:
        """Return a copy of the current Q-table."""
        with self._lock:
            return {s: dict(a_vals) for s, a_vals in self._q.items()}

    def top_strategies(self, top_k: int = 5) -> list[dict]:
        """Return the top-k (state, action) pairs by Q-value."""
        entries = []
        with self._lock:
            for state, actions in self._q.items():
                for action, q_val in actions.items():
                    entries.append({"state": state, "action": action, "q_value": q_val})
        entries.sort(key=lambda x: x["q_value"], reverse=True)
        return entries[:top_k]

    def reset(self) -> None:
        """Clear Q-table and replay buffer (for testing)."""
        with self._lock:
            self._q.clear()
            self._replay_buffer.clear()

    def export_policy_as_archetype(
        self,
        archetype_name: str = "memrl_policy",
        top_k: int = 10,
        min_q_value: float = 0.5,
    ) -> dict:
        """Serialize top Q-table strategies into an archetype and commit it.

        Args:
            archetype_name: Logical name for the generated archetype.
            top_k: Number of top strategies to consider.
            min_q_value: Minimum Q-value threshold for inclusion.

        Returns:
            Status dict with ``"status"`` key (``"committed"`` or ``"skipped"``).
        """
        strategies = self.top_strategies(top_k)
        strategies = [s for s in strategies if s["q_value"] >= min_q_value]

        if not strategies:
            return {"status": "skipped", "reason": "no strategies above threshold"}

        archetype_code = self._generate_archetype_code(archetype_name, strategies)

        try:
            import importlib
            mod = importlib.import_module(
                "organs.D_Genesis.organs.archetype_extractor",
            )
            extractor = mod.ArchetypeExtractor()
            success = extractor.commit_archetype(archetype_code, archetype_name)
            if not success:
                _log.warning("MEMRL: archetype commit returned False for '%s'", archetype_name)
        except Exception:  # noqa: BLE001
            _log.exception("MEMRL: failed to commit archetype '%s'", archetype_name)
            return {"status": "error", "reason": "commit failed"}

        return {
            "status": "committed",
            "archetype_name": archetype_name,
            "strategy_count": len(strategies),
        }

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _generate_archetype_code(self, name: str, strategies: list[dict]) -> str:
        """Generate Python archetype source encoding the learned policy."""
        return (
            f'# ---\n'
            f'# domain: D-Genesis\n'
            f'# layer: archetype\n'
            f'# status: auto-generated\n'
            f'# source: memrl_engine\n'
            f'# ---\n'
            f'"""Auto-generated RL policy archetype: {name}\n'
            f'\n'
            f'Generated from MEMRLEngine Q-table with {len(strategies)} top strategies.\n'
            f'"""\n'
            f'from __future__ import annotations\n'
            f'\n'
            f'POLICY_NAME = "{name}"\n'
            f'STRATEGY_COUNT = {len(strategies)}\n'
            f'\n'
            f'# Learned state\u2192action mappings (sorted by Q-value descending)\n'
            f'STRATEGIES: list[dict] = {json.dumps(strategies, indent=2)}\n'
            f'\n'
            f'\n'
            f'def select_action(state: str, default: str = "explore") -> str:\n'
            f'    """Select best action for given state based on learned policy."""\n'
            f'    for s in STRATEGIES:\n'
            f'        if s["state"] == state:\n'
            f'            return s["action"]\n'
            f'    return default\n'
            f'\n'
            f'\n'
            f'def get_q_value(state: str, action: str) -> float:\n'
            f'    """Get Q-value for a state-action pair."""\n'
            f'    for s in STRATEGIES:\n'
            f'        if s["state"] == state and s["action"] == action:\n'
            f'            return s["q_value"]\n'
            f'    return 0.0\n'
        )

    def _get_q(self, state: str, action: str) -> float:
        return self._q.get(state, {}).get(action, 0.0)

    def _set_q(self, state: str, action: str, value: float) -> None:
        self._q.setdefault(state, {})[action] = value

    def _connect(self) -> sqlite3.Connection:
        return managed_connection(sqlite3.connect(self._db_path))

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS transitions "
                "(id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "state TEXT, action TEXT, reward REAL, next_state TEXT, done INTEGER, ts REAL)"
            )
            conn.execute(
                "CREATE TABLE IF NOT EXISTS q_table "
                "(state TEXT, action TEXT, q_value REAL, "
                "PRIMARY KEY (state, action))"
            )

    def _load_from_db(self) -> None:
        """Restore Q-table from persistent storage."""
        with self._connect() as conn:
            rows = conn.execute("SELECT state, action, q_value FROM q_table").fetchall()
        for state, action, q_val in rows:
            self._q.setdefault(state, {})[action] = q_val
        if rows:
            _log.info("MEMRL: loaded %d Q-table entries from DB", len(rows))

    def _persist_transition(self, t: Transition) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO transitions (state,action,reward,next_state,done,ts) "
                "VALUES (?,?,?,?,?,?)",
                (t.state, t.action, t.reward, t.next_state, int(t.done), time.time()),
            )

    def save_q_table(self) -> None:
        """Persist the current Q-table to SQLite."""
        with self._lock:
            snapshot = {s: dict(av) for s, av in self._q.items()}
        with self._connect() as conn:
            conn.execute("DELETE FROM q_table")
            conn.executemany(
                "INSERT INTO q_table (state, action, q_value) VALUES (?,?,?)",
                [
                    (state, action, q_val)
                    for state, actions in snapshot.items()
                    for action, q_val in actions.items()
                ],
            )
        _log.debug("MEMRL: Q-table persisted (%d entries)", sum(len(v) for v in snapshot.values()))
