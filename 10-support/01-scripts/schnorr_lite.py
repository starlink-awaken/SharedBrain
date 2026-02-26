import hashlib
import hmac
import os


class SchnorrLite:
    """Prototype for lightweight ZK-PoA proofs."""
    def __init__(self, secret_key: str = None):
        self.secret_key = secret_key or os.getenv('SHAREDBRAIN_SOVEREIGN_KEY', 'dev-key-123')

    def generate_proof(self, agent_id: str, intent_hash: str) -> str:
        """Generates a proof based on agent ID and its intended action."""
        message = f'{agent_id}:{intent_hash}'
        return hmac.new(
            self.secret_key.encode(),
            message.encode(),
            hashlib.sha256
        ).hexdigest()

    def verify_proof(self, agent_id: str, intent_hash: str, proof: str) -> bool:
        expected = self.generate_proof(agent_id, intent_hash)
        return hmac.compare_digest(expected, proof)
