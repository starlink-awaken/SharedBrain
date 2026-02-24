import hashlib


class GeneMaster:
    """
    70/30 Hybrid Incubation & Stable Entropy Seed (RFC-002).
    """

    @staticmethod
    def calculate_entropy_seed(
        device_fingerprint: str, temporal_epoch_hash: str, user_core_value_vector: str
    ) -> str:
        """Calculate a stable entropy seed for an agent."""
        raw = f"{device_fingerprint}:{temporal_epoch_hash}:{user_core_value_vector}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    @staticmethod
    def construct_hybrid_prompt(
        role_class: str, hard_logic: str, soft_traits: str, entropy_seed: str
    ) -> str:
        """Construct the 70/30 hybrid prompt."""
        return f"""
[SYSTEM_PROMPT]
Role: {role_class}
Entropy Seed: {entropy_seed}

[HARD_LOGIC_70_PERCENT]
{hard_logic}

[SOFT_TRAITS_30_PERCENT]
{soft_traits}

[CONFLICT_RESOLUTION]
If Hard Logic and Soft Traits conflict, Hard Logic ALWAYS overrides.
"""
