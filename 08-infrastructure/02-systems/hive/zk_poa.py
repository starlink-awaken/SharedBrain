import hashlib
import hmac
import os


class ZKPoA:
    """
    Zero-Knowledge Proof of Alignment (ZK-PoA) implementation.
    Uses HMAC-SHA256 for challenge-response authentication.
    """

    @staticmethod
    def hash_directory(path: str) -> str:
        """Calculate a stable SHA-256 hash of a directory's contents."""
        hasher = hashlib.sha256()
        if not os.path.exists(path):
            return hasher.hexdigest()

        for root, _, files in sorted(os.walk(path)):
            for file in sorted(files):
                filepath = os.path.join(root, file)
                with open(filepath, "rb") as f:
                    while chunk := f.read(8192):
                        hasher.update(chunk)
        return hasher.hexdigest()

    @staticmethod
    def generate_proof(nonce: str, directory_hash: str, secret_key: str) -> str:
        """Generate an HMAC-SHA256 proof using the directory hash and a nonce."""
        message = f"{directory_hash}:{nonce}".encode("utf-8")
        key = secret_key.encode("utf-8")
        return hmac.new(key, message, hashlib.sha256).hexdigest()

    @staticmethod
    def verify_proof(proof: str, nonce: str, expected_hash: str, secret_key: str) -> bool:
        """Verify the provided HMAC-SHA256 proof."""
        expected_proof = ZKPoA.generate_proof(nonce, expected_hash, secret_key)
        return hmac.compare_digest(proof, expected_proof)
