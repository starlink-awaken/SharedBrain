import math
import time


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

    def calculate_cost(self, urgency: float = 1.0, complexity: float = 1.0) -> float:
        """
        Dynamic Cost Algorithm:
        Cost = Base(0.5) + (Urgency * 0.3) + (Complexity * 0.2)
        """
        return 0.5 + (urgency * 0.3) + (complexity * 0.2)

    def stake(self, agent_id: str, amount: float):
        self._ensure_agent(agent_id)
        res = self.memory.execute_read(
            "SELECT eu_balance FROM agents WHERE agent_id = ?", (agent_id,)
        )
        balance = res[0]["eu_balance"]
        if balance < amount:
            raise ValueError(f"Insufficient EU. Required: {amount:.2f}, Available: {balance:.2f}")
        self.memory.execute_write(
            "UPDATE agents SET eu_balance = eu_balance - ? WHERE agent_id = ?", (amount, agent_id)
        )

    def slash(self, agent_id: str, amount: float):
        # Implementation for slashing on failure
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
        # Logarithmic growth: gains diminish as reputation grows
        r_new = r_old + (task_difficulty / max(1.0, math.log(r_old + 2.0)))
        self.memory.execute_write(
            "UPDATE agents SET reputation = ? WHERE agent_id = ?", (r_new, agent_id)
        )


class ResonanceBucket:
    """
    Cognitive Resonance Regulator (RFC-005).
    Balances Proactivity vs. Disturbance via Token Bucket.
    """

    def __init__(self, memory):
        self.memory = memory

    def _ensure_bucket(self, agent_id: str):
        res = self.memory.execute_read(
            "SELECT * FROM resonance_buckets WHERE agent_id = ?", (agent_id,)
        )
        if not res:
            self.memory.execute_write(
                "INSERT INTO resonance_buckets (agent_id, tokens, last_refill) VALUES (?, ?, ?)", 
                (agent_id, 10.0, time.time())
            )

    def get_status(self, agent_id: str) -> dict:
        self._ensure_bucket(agent_id)
        res = self.memory.execute_read(
            "SELECT tokens FROM resonance_buckets WHERE agent_id = ?", (agent_id,)
        )
        tokens = res[0]["tokens"]
        
        # Determine Resonance Mode
        if tokens > 8.0: mode = "PARTNER"  # High proactivity
        elif tokens > 3.0: mode = "TOOL"    # Passive execution
        else: mode = "RESTRICTED"          # Minimal response
        
        return {"tokens": tokens, "mode": mode}

    def consume(self, agent_id: str, amount: float = 1.0) -> bool:
        self._ensure_bucket(agent_id)
        status = self.get_status(agent_id)
        if status['tokens'] >= amount:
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
