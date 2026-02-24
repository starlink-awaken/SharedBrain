import math


class NectarLedger:
    """EU Staking & Slashing Economy Model (RFC-004)."""

    def __init__(self, memory):
        self.memory = memory

    def _ensure_agent(self, agent_id: str):
        res = self.memory.execute_read("SELECT * FROM agents WHERE agent_id = ?", (agent_id,))
        if not res:
            self.memory.execute_write(
                "INSERT INTO agents (agent_id, eu_balance, reputation) VALUES (?, ?, ?)",
                (agent_id, 100.0, 0.0),
            )

    def stake(self, agent_id: str, amount: float):
        self._ensure_agent(agent_id)
        res = self.memory.execute_read(
            "SELECT eu_balance FROM agents WHERE agent_id = ?", (agent_id,)
        )
        balance = res[0]["eu_balance"]
        if balance < amount:
            raise ValueError(f"Insufficient EU. Required: {amount}, Available: {balance}")
        self.memory.execute_write(
            "UPDATE agents SET eu_balance = eu_balance - ? WHERE agent_id = ?", (amount, agent_id)
        )

    def slash(self, agent_id: str, amount: float):
        # Staked amount is already deducted, so slashing just means we don't return it.
        # We could record the slash event here.
        pass

    def mint(self, agent_id: str, amount: float):
        self._ensure_agent(agent_id)
        self.memory.execute_write(
            "UPDATE agents SET eu_balance = eu_balance + ? WHERE agent_id = ?", (amount, agent_id)
        )


class ReputationManager:
    """Logarithmic Reputation System (RFC-006)."""

    def __init__(self, memory):
        self.memory = memory

    def add_score(self, agent_id: str, task_difficulty: float):
        res = self.memory.execute_read(
            "SELECT reputation FROM agents WHERE agent_id = ?", (agent_id,)
        )
        if not res:
            return
        r_old = res[0]["reputation"]
        r_new = r_old + (task_difficulty / max(1.0, math.log(r_old + 2.0)))
        self.memory.execute_write(
            "UPDATE agents SET reputation = ? WHERE agent_id = ?", (r_new, agent_id)
        )


class ResonanceBucket:
    """Resonance Budget (Token Bucket) (RFC-005)."""

    def __init__(self, memory):
        self.memory = memory

    def _ensure_bucket(self, agent_id: str):
        res = self.memory.execute_read(
            "SELECT * FROM resonance_buckets WHERE agent_id = ?", (agent_id,)
        )
        if not res:
            self.memory.execute_write(
                "INSERT INTO resonance_buckets (agent_id, tokens) VALUES (?, ?)", (agent_id, 10.0)
            )

    def consume(self, agent_id: str, amount: float = 1.0) -> bool:
        self._ensure_bucket(agent_id)
        res = self.memory.execute_read(
            "SELECT tokens FROM resonance_buckets WHERE agent_id = ?", (agent_id,)
        )
        tokens = res[0]["tokens"]
        if tokens >= amount:
            self.memory.execute_write(
                "UPDATE resonance_buckets SET tokens = tokens - ? WHERE agent_id = ?",
                (amount, agent_id),
            )
            return True
        return False

    def apply_feedback(self, agent_id: str, feedback: str):
        self._ensure_bucket(agent_id)
        if feedback == "accept":
            self.memory.execute_write(
                "UPDATE resonance_buckets SET tokens = tokens + 2.0 WHERE agent_id = ?", (agent_id,)
            )
        elif feedback == "reject":
            self.memory.execute_write(
                "UPDATE resonance_buckets SET tokens = MAX(0.0, tokens - 3.0) WHERE agent_id = ?",
                (agent_id,),
            )
