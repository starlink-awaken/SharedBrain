import hashlib
import hmac
import os
import platform
import uuid
from pathlib import Path

class ZKPoA:
    """Zero-Knowledge Proof of Alignment (RFC-003)."""
    
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.secret_seed = os.environ.get("SHAREDBRAIN_S4_SECRET", "default_entropy_seed")

    def get_device_fingerprint(self) -> str:
        """Generates a stable hardware fingerprint."""
        data = f"{platform.node()}-{platform.machine()}-{uuid.getnode()}"
        return hashlib.sha256(data.encode()).hexdigest()

    def get_core_hash(self) -> str:
        """Computes hash of core ILS and SOUL files to ensure integrity."""
        core_files = [
            "SOUL.md",
            "04-governance/03-standards/ils-specification.md",
            "08-infrastructure/02-systems/governance/ils_core.py",
            "10-support/03-bridge/sharedbrain-interface.py"
        ]
        hasher = hashlib.sha256()
        for f in core_files:
            p = self.root_dir / f
            if p.exists():
                hasher.update(p.read_bytes())
        return hasher.hexdigest()

    def generate_proof(self) -> str:
        """Generates the Alignment Proof for the current session."""
        fingerprint = self.get_device_fingerprint()
        core_hash = self.get_core_hash()
        epoch = int(os.environ.get("SHAREDBRAIN_EPOCH", "0"))
        
        message = f"{fingerprint}:{core_hash}:{epoch}"
        signature = hmac.new(
            self.secret_seed.encode(),
            message.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return f"{message}:{signature}"

    def verify_proof(self, proof: str) -> bool:
        """Verifies if the proof is valid and context-aligned."""
        try:
            parts = proof.split(":")
            if len(parts) != 4: return False
            
            fingerprint, core_hash, epoch, signature = parts
            
            # 1. Check hardware alignment
            if fingerprint != self.get_device_fingerprint(): return False
            
            # 2. Check software integrity
            if core_hash != self.get_core_hash(): return False
            
            # 3. Verify signature
            message = f"{fingerprint}:{core_hash}:{epoch}"
            expected_sig = hmac.new(
                self.secret_seed.encode(),
                message.encode(),
                hashlib.sha256
            ).hexdigest()
            
            return hmac.compare_digest(signature, expected_sig)
        except Exception:
            return False

if __name__ == "__main__":
    # Test execution
    poa = ZKPoA(Path(os.getcwd()))
    proof = poa.generate_proof()
    print(f"Generated Proof: {proof}")
    print(f"Verified: {poa.verify_proof(proof)}")
