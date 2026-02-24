import hashlib
import hmac
import os
from pathlib import Path
from zk_poa import ZKPoA

class SovereignKeyManager:
    """
    Sovereign Key Distribution System (RFC-011).
    Derives delegate keys for Digital Twins based on Master Secret and Hardware Fingerprint.
    """
    
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.poa = ZKPoA(root_dir)
        self.master_secret = os.environ.get("SHAREDBRAIN_MASTER_SECRET", "prime_genesis_entropy")
        self.fingerprint = self.poa.get_device_fingerprint()

    def derive_twin_key(self, twin_id: str) -> str:
        """
        Derives a sub-key for a specific Digital Twin.
        Formula: HMAC_SHA256(Master_Secret, Fingerprint + Twin_ID)
        """
        salt = self.fingerprint.encode()
        message = twin_id.encode()
        
        # Double layer derivation for security
        base_key = hmac.new(self.master_secret.encode(), salt, hashlib.sha256).digest()
        twin_key = hmac.new(base_key, message, hashlib.sha256).hexdigest()
        
        return twin_key

    def sign_action(self, twin_key: str, action_data: str) -> str:
        """Signs an action with the twin's delegate key."""
        return hmac.new(twin_key.encode(), action_data.encode(), hashlib.sha256).hexdigest()

    def verify_action(self, twin_id: str, action_data: str, signature: str) -> bool:
        """Verifies if an action was signed by the legitimate delegate key."""
        expected_key = self.derive_twin_key(twin_id)
        expected_sig = self.sign_action(expected_key, action_data)
        return hmac.compare_digest(signature, expected_sig)

if __name__ == "__main__":
    km = SovereignKeyManager(Path(os.getcwd()))
    t_id = "@DigitalTwin-01"
    key = km.derive_twin_key(t_id)
    print(f"Twin ID: {t_id}")
    print(f"Derived Key: {key[:16]}... (Truncated)")
    
    action = "EXECUTE_PURCHASE_CONTRACT_001"
    sig = km.sign_action(key, action)
    print(f"Action: {action}")
    print(f"Signature: {sig}")
    print(f"Verification: {km.verify_action(t_id, action, sig)}")
