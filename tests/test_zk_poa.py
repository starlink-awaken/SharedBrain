import os
import sys
import tempfile
from pathlib import Path

# Add the hive system to path
sys.path.insert(0, str(Path(__file__).parent.parent / "08-infrastructure" / "02-systems" / "hive"))

from zk_poa import ZKPoA


def test_zk_poa_flow():
    secret_key = "super_secret_dev_key"
    nonce = "random_nonce_12345"

    with tempfile.TemporaryDirectory() as temp_dir:
        # Create dummy files to hash
        with open(os.path.join(temp_dir, "rule1.txt"), "w") as f:
            f.write("Rule 1")

        dir_hash = ZKPoA.hash_directory(temp_dir)

        # Generate proof
        proof = ZKPoA.generate_proof(nonce, dir_hash, secret_key)

        # Verify proof (Success)
        assert ZKPoA.verify_proof(proof, nonce, dir_hash, secret_key) is True

        # Verify proof (Failure - wrong nonce)
        assert ZKPoA.verify_proof(proof, "wrong_nonce", dir_hash, secret_key) is False

        # Verify proof (Failure - wrong hash)
        assert ZKPoA.verify_proof(proof, nonce, "wrong_hash", secret_key) is False

        # Verify proof (Failure - wrong key)
        assert ZKPoA.verify_proof(proof, nonce, dir_hash, "wrong_key") is False
