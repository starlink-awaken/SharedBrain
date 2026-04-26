# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---

class TelomereHealthScorer:
    """Autonomously synthesized tool v1.0.0"""
    def score(self, coffee_cups: int, crispr_active: bool) -> float:
        base = 1.0
        if coffee_cups > 3: base -= 0.2
        if crispr_active: base += 0.5
        return round(base, 2)
