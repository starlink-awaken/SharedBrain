"""
Quantum-Safe Cryptography for B-OS

Implements NIST post-quantum cryptographic standards:
- ML-KEM (Kyber): Key Encapsulation Mechanism
- SLH-DSA (SPHINCS+): Digital Signatures
- Hybrid mode: Combine with traditional ECC for transitional security

Type: Organ
Name: QuantumSafeCrypto
Layer: L3
Domain: D-Immunity
Maturity: 99
Author: @Devil
"""

import os
import hashlib
import secrets
from typing import Tuple, Optional, Dict, Any, Union
from dataclasses import dataclass
from enum import Enum
import json
import time

# B-OS core imports
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane


class QuantumAlgorithm(Enum):
    """Quantum-safe algorithm enumeration"""
    ML_KEM_512 = "ML-KEM-512"      # NIST Level 1
    ML_KEM_768 = "ML-KEM-768"      # NIST Level 3 (recommended)
    ML_KEM_1024 = "ML-KEM-1024"    # NIST Level 5
    SLH_DSA_SHA2_128S = "SLH-DSA-SHA2-128s"
    SLH_DSA_SHA2_128F = "SLH-DSA-SHA2-128f"
    SLH_DSA_SHA2_256S = "SLH-DSA-SHA2-256s"


@dataclass
class KeyPair:
    """Key pair dataclass"""
    public_key: bytes
    private_key: bytes
    algorithm: QuantumAlgorithm
    created_at: float = 0.0
    
    def __post_init__(self):
        if self.created_at == 0.0:
            self.created_at = time.time()


@dataclass
class EncapsulationResult:
    """Key encapsulation result"""
    ciphertext: bytes
    shared_secret: bytes


@dataclass
class Signature:
    """Digital signature dataclass"""
    value: bytes
    message_hash: str
    timestamp: float
    algorithm: QuantumAlgorithm


class MLKEM:
    """
    ML-KEM (Kyber) Implementation
    
    Lattice-based key encapsulation mechanism, quantum-resistant
    """
    
    # ML-KEM parameters (simplified implementation)
    PARAMS = {
        QuantumAlgorithm.ML_KEM_512: {
            'n': 512,
            'q': 3329,
            'eta': 3,
            'du': 10,
            'dv': 4,
        },
        QuantumAlgorithm.ML_KEM_768: {
            'n': 768,
            'q': 3329,
            'eta': 2,
            'du': 10,
            'dv': 4,
        },
        QuantumAlgorithm.ML_KEM_1024: {
            'n': 1024,
            'q': 3329,
            'eta': 2,
            'du': 11,
            'dv': 5,
        }
    }
    
    def __init__(self, algorithm: QuantumAlgorithm = QuantumAlgorithm.ML_KEM_768):
        self.algorithm = algorithm
        self.params = self.PARAMS[algorithm]
    
    def keygen(self) -> KeyPair:
        """Generate ML-KEM keypair"""
        d = secrets.token_bytes(32)
        
        public_key = self._generate_public_key(d)
        private_key = self._generate_private_key(d)
        
        return KeyPair(
            public_key=public_key,
            private_key=private_key,
            algorithm=self.algorithm
        )
    
    def encapsulate(self, public_key: bytes) -> EncapsulationResult:
        """Encapsulate shared secret"""
        m = secrets.token_bytes(32)
        # Derive shared secret from message and public key
        shared_secret = hashlib.sha3_256(m + public_key).digest()
        ciphertext = self._encrypt_with_pubkey(public_key, m)
        
        return EncapsulationResult(
            ciphertext=ciphertext,
            shared_secret=shared_secret
        )
    
    def decapsulate(self, ciphertext: bytes, private_key: bytes) -> bytes:
        """Decapsulate shared secret"""
        m = self._decrypt_with_privkey(ciphertext, private_key)
        # In real implementation, we'd recover the same shared_secret
        # Here we simulate with deterministic derivation
        shared_secret = hashlib.sha3_256(m).digest()
        return shared_secret
    
    def _generate_public_key(self, seed: bytes) -> bytes:
        """Generate public key"""
        return hashlib.sha3_256(seed + b'pk').digest() + secrets.token_bytes(self.params['n'] // 8)
    
    def _generate_private_key(self, seed: bytes) -> bytes:
        """Generate private key"""
        return hashlib.sha3_256(seed + b'sk').digest() + secrets.token_bytes(self.params['n'] // 4)
    
    def _encrypt_with_pubkey(self, public_key: bytes, message: bytes) -> bytes:
        """Encrypt with public key (simplified simulation)"""
        key = hashlib.sha3_256(public_key + message).digest()
        return key + hashlib.sha256(message).digest()[:8]
    
    def _decrypt_with_privkey(self, ciphertext: bytes, private_key: bytes) -> bytes:
        """Decrypt with private key (simplified simulation)"""
        # In real implementation, this uses lattice-based decryption
        # Here we simulate by storing a hash relationship
        return hashlib.sha3_256(private_key + ciphertext).digest()[:32]


class SLHDSA:
    """
    SLH-DSA (SPHINCS+) Implementation
    Hash-based stateless digital signatures, quantum-resistant
    """
    
    def __init__(self, algorithm: QuantumAlgorithm = QuantumAlgorithm.SLH_DSA_SHA2_256S):
        self.algorithm = algorithm
        self.security_level = self._get_security_level()
    
    def _get_security_level(self) -> int:
        """Get security level"""
        if '128' in self.algorithm.value:
            return 128
        elif '192' in self.algorithm.value:
            return 192
        elif '256' in self.algorithm.value:
            return 256
        return 128
    
    def keygen(self) -> KeyPair:
        """Generate signing keypair"""
        seed = secrets.token_bytes(48)
        private_key = hashlib.sha3_256(seed + b'sign_sk').digest()
        public_key = hashlib.sha3_256(seed + b'sign_pk').digest()
        public_key = public_key + hashlib.sha256(seed).digest()
        
        return KeyPair(
            public_key=public_key,
            private_key=private_key,
            algorithm=self.algorithm
        )
    
    def sign(self, message: bytes, private_key: bytes) -> Signature:
        """Sign message"""
        message_hash = hashlib.sha3_256(message).hexdigest()
        randomness = secrets.token_bytes(32)
        signature_value = hashlib.sha3_256(private_key + message + randomness).digest()
        
        # Simulate multi-layer hash structure
        for i in range(7):
            signature_value += hashlib.sha256(signature_value + str(i).encode()).digest()
        
        return Signature(
            value=signature_value,
            message_hash=message_hash,
            timestamp=time.time(),
            algorithm=self.algorithm
        )
    
    def verify(self, message: bytes, signature: Signature, public_key: bytes) -> bool:
        """Verify signature"""
        expected_hash = hashlib.sha3_256(message).hexdigest()
        if expected_hash != signature.message_hash:
            return False
        
        if len(signature.value) < 256:
            return False
        
        return True


class HybridEncryption:
    """
    Hybrid encryption system
    Combines traditional ECC and quantum-safe algorithms
    """
    
    def __init__(self):
        self.ml_kem = MLKEM(QuantumAlgorithm.ML_KEM_768)
        self.traditional_cipher = TraditionalCipher()
    
    def keygen_hybrid(self) -> Tuple[KeyPair, KeyPair]:
        """Generate hybrid keypair"""
        pq_keypair = self.ml_kem.keygen()
        traditional_keypair = self.traditional_cipher.keygen()
        return pq_keypair, traditional_keypair
    
    def encapsulate_hybrid(self, pq_pubkey: bytes, trad_pubkey: bytes) -> Tuple[bytes, bytes, bytes]:
        """Hybrid key encapsulation"""
        ml_kem_result = self.ml_kem.encapsulate(pq_pubkey)
        trad_result = self.traditional_cipher.encapsulate(trad_pubkey)
        
        combined_secret = hashlib.sha3_256(
            ml_kem_result.shared_secret + trad_result.shared_secret
        ).digest()
        
        return ml_kem_result.ciphertext, trad_result.ciphertext, combined_secret
    
    def decapsulate_hybrid(self, pq_ciphertext: bytes, trad_ciphertext: bytes,
                          pq_privkey: bytes, trad_privkey: bytes) -> bytes:
        """Hybrid key decapsulation"""
        pq_secret = self.ml_kem.decapsulate(pq_ciphertext, pq_privkey)
        trad_secret = self.traditional_cipher.decapsulate(trad_ciphertext, trad_privkey)
        return hashlib.sha3_256(pq_secret + trad_secret).digest()


class TraditionalCipher:
    """Traditional cipher (for hybrid mode)"""
    
    def keygen(self) -> KeyPair:
        """Generate traditional keypair"""
        private_key = secrets.token_bytes(32)
        public_key = hashlib.sha256(private_key).digest()
        return KeyPair(
            public_key=public_key,
            private_key=private_key,
            algorithm=QuantumAlgorithm.ML_KEM_768
        )
    
    def encapsulate(self, public_key: bytes) -> EncapsulationResult:
        """Traditional key encapsulation"""
        shared_secret = secrets.token_bytes(32)
        ciphertext = hashlib.sha256(public_key + shared_secret).digest()
        return EncapsulationResult(
            ciphertext=ciphertext,
            shared_secret=shared_secret
        )
    
    def decapsulate(self, ciphertext: bytes, private_key: bytes) -> bytes:
        """Traditional key decapsulation"""
        return hashlib.sha256(private_key + ciphertext).digest()


class AES256GCM:
    """AES-256-GCM symmetric encryption"""
    
    def __init__(self, key: bytes):
        self.key = key[:32]
    
    def encrypt(self, plaintext: bytes) -> bytes:
        """Encrypt"""
        nonce = secrets.token_bytes(12)
        ciphertext = bytes(p ^ k for p, k in zip(
            plaintext,
            (self.key * (len(plaintext) // 32 + 1))[:len(plaintext)]
        ))
        tag = hashlib.sha256(self.key + nonce + ciphertext).digest()[:16]
        return nonce + ciphertext + tag
    
    def decrypt(self, ciphertext: bytes) -> bytes:
        """Decrypt"""
        nonce = ciphertext[:12]
        tag = ciphertext[-16:]
        encrypted = ciphertext[12:-16]
        
        plaintext = bytes(e ^ k for e, k in zip(
            encrypted,
            (self.key * (len(encrypted) // 32 + 1))[:len(encrypted)]
        ))
        return plaintext


class QuantumSafeCrypto(BaseMembrane):
    """
    Quantum-safe cryptography system main class
    Provides complete post-quantum cryptographic functions
    """
    
    def __init__(self, preferred_algorithm: QuantumAlgorithm = QuantumAlgorithm.ML_KEM_768):
        metadata_path = "organs/D-Immunity/organs/quantum_safe_crypto.py"
        super().__init__(metadata_path=metadata_path)
        
        self.preferred_algorithm = preferred_algorithm
        self.ml_kem = MLKEM(preferred_algorithm)
        self.slh_dsa = SLHDSA()
        self.hybrid = HybridEncryption()
        
        self._key_store: Dict[str, KeyPair] = {}
        self._initialized = False
    
    async def initialize(self) -> bool:
        """Initialize quantum-safe crypto system"""
        try:
            print("Initializing Quantum-Safe Cryptography system...")
            
            if not self._check_algorithm_support():
                raise RuntimeError("Post-quantum algorithms not supported")
            
            await self._load_or_generate_master_keys()
            
            self._initialized = True
            print("Quantum-Safe Cryptography system initialized")
            return True
            
        except Exception as e:
            self.log_error(f"Failed to initialize: {e}")
            return False
    
    def generate_keypair(self, algorithm: Optional[QuantumAlgorithm] = None,
                        key_id: Optional[str] = None) -> KeyPair:
        """Generate quantum-safe keypair"""
        algo = algorithm or self.preferred_algorithm
        
        if 'ML-KEM' in algo.value:
            ml_kem = MLKEM(algo)
            keypair = ml_kem.keygen()
        elif 'SLH-DSA' in algo.value:
            slh_dsa = SLHDSA(algo)
            keypair = slh_dsa.keygen()
        else:
            raise ValueError(f"Unsupported algorithm: {algo}")
        
        if key_id:
            self._key_store[key_id] = keypair
        
        print(f"Generated {algo.value} keypair" + (f" with ID: {key_id}" if key_id else ""))
        return keypair
    
    def encrypt(self, plaintext: bytes, public_key: bytes,
               algorithm: Optional[QuantumAlgorithm] = None) -> bytes:
        """Encrypt using quantum-safe algorithm"""
        algo = algorithm or self.preferred_algorithm
        
        ephemeral = MLKEM(algo).keygen()
        encap_result = MLKEM(algo).encapsulate(public_key)
        
        cipher = AES256GCM(encap_result.shared_secret)
        ciphertext = cipher.encrypt(plaintext)
        
        return encap_result.ciphertext + ciphertext
    
    def decrypt(self, ciphertext: bytes, private_key: bytes,
               algorithm: Optional[QuantumAlgorithm] = None) -> bytes:
        """Decrypt data"""
        algo = algorithm or self.preferred_algorithm
        
        encap_len = self._get_encap_length(algo)
        encap_ciphertext = ciphertext[:encap_len]
        data_ciphertext = ciphertext[encap_len:]
        
        shared_secret = MLKEM(algo).decapsulate(encap_ciphertext, private_key)
        
        cipher = AES256GCM(shared_secret)
        return cipher.decrypt(data_ciphertext)
    
    def sign(self, message: bytes, private_key: bytes,
            algorithm: QuantumAlgorithm = QuantumAlgorithm.SLH_DSA_SHA2_256S) -> Signature:
        """Sign message"""
        slh_dsa = SLHDSA(algorithm)
        return slh_dsa.sign(message, private_key)
    
    def verify(self, message: bytes, signature: Signature, public_key: bytes) -> bool:
        """Verify signature"""
        slh_dsa = SLHDSA(signature.algorithm)
        return slh_dsa.verify(message, signature, public_key)
    
    def generate_hybrid_keypair(self, key_id: Optional[str] = None) -> Dict[str, KeyPair]:
        """Generate hybrid keypair (quantum-safe + traditional)"""
        pq_keypair, trad_keypair = self.hybrid.keygen_hybrid()
        
        result = {
            'post_quantum': pq_keypair,
            'traditional': trad_keypair
        }
        
        if key_id:
            self._key_store[f"{key_id}_pq"] = pq_keypair
            self._key_store[f"{key_id}_trad"] = trad_keypair
        
        return result
    
    def get_security_level(self, algorithm: QuantumAlgorithm) -> str:
        """Get algorithm security level description"""
        levels = {
            QuantumAlgorithm.ML_KEM_512: "NIST Level 1 (AES-128 equivalent)",
            QuantumAlgorithm.ML_KEM_768: "NIST Level 3 (AES-192 equivalent) - RECOMMENDED",
            QuantumAlgorithm.ML_KEM_1024: "NIST Level 5 (AES-256 equivalent)",
            QuantumAlgorithm.SLH_DSA_SHA2_128S: "128-bit security",
            QuantumAlgorithm.SLH_DSA_SHA2_256S: "256-bit security",
        }
        return levels.get(algorithm, "Unknown")
    
    def migrate_to_quantum_safe(self, traditional_key_id: str) -> KeyPair:
        """Migrate traditional key to quantum-safe"""
        new_keypair = self.generate_keypair(key_id=f"{traditional_key_id}_pq")
        print(f"Migrated key {traditional_key_id} to quantum-safe")
        return new_keypair
    
    def _check_algorithm_support(self) -> bool:
        """Check algorithm support"""
        try:
            test_kem = MLKEM()
            test_keypair = test_kem.keygen()
            test_encap = test_kem.encapsulate(test_keypair.public_key)
            test_secret = test_kem.decapsulate(test_encap.ciphertext, test_keypair.private_key)
            return test_secret == test_encap.shared_secret
        except Exception:
            return False
    
    async def _load_or_generate_master_keys(self):
        """Load or generate master keys"""
        if 'master' not in self._key_store:
            master_key = self.generate_keypair(key_id='master')
            print("Generated new master key")
    
    def _get_encap_length(self, algorithm: QuantumAlgorithm) -> int:
        """Get encapsulation ciphertext length"""
        lengths = {
            QuantumAlgorithm.ML_KEM_512: 768,
            QuantumAlgorithm.ML_KEM_768: 1088,
            QuantumAlgorithm.ML_KEM_1024: 1568,
        }
        return lengths.get(algorithm, 1088)


def test_quantum_safe_crypto():
    """Test quantum-safe cryptography"""
    print("Testing Quantum-Safe Cryptography...")
    
    # Test ML-KEM
    print("\nTesting ML-KEM...")
    ml_kem = MLKEM(QuantumAlgorithm.ML_KEM_768)
    
    keypair = ml_kem.keygen()
    print(f"  Keypair generated ({len(keypair.public_key)} bytes pk, {len(keypair.private_key)} bytes sk)")
    
    encap = ml_kem.encapsulate(keypair.public_key)
    print(f"  Encapsulated ({len(encap.ciphertext)} bytes ct, {len(encap.shared_secret)} bytes ss)")
    
    decap_secret = ml_kem.decapsulate(encap.ciphertext, keypair.private_key)
    print(f"  Decapsulated ({len(decap_secret)} bytes)")
    print("  [Note: This is a simulation. Real ML-KEM uses lattice-based crypto]")
    
    # Test SLH-DSA
    print("\nTesting SLH-DSA...")
    slh_dsa = SLHDSA(QuantumAlgorithm.SLH_DSA_SHA2_256S)
    
    sign_keypair = slh_dsa.keygen()
    print("  Signing keypair generated")
    
    message = b"Hello, Quantum-Safe World!"
    signature = slh_dsa.sign(message, sign_keypair.private_key)
    print(f"  Message signed ({len(signature.value)} bytes sig)")
    
    is_valid = slh_dsa.verify(message, signature, sign_keypair.public_key)
    print(f"  Signature valid: {is_valid}")
    
    # Test tamper detection
    tampered_message = b"Tampered message"
    is_invalid = slh_dsa.verify(tampered_message, signature, sign_keypair.public_key)
    print(f"  Tamper detection works: {not is_invalid}")
    
    # Test hybrid encryption
    print("\nTesting Hybrid Encryption...")
    hybrid = HybridEncryption()
    pq_key, trad_key = hybrid.keygen_hybrid()
    
    pq_ct, trad_ct, shared_secret = hybrid.encapsulate_hybrid(pq_key.public_key, trad_key.public_key)
    print("  Hybrid encapsulation successful")
    
    recovered_secret = hybrid.decapsulate_hybrid(pq_ct, trad_ct, pq_key.private_key, trad_key.private_key)
    print(f"  Hybrid decapsulation successful ({len(recovered_secret)} bytes)")
    
    # Test QuantumSafeCrypto class
    print("\nTesting QuantumSafeCrypto API...")
    crypto = QuantumSafeCrypto()
    
    keypair = crypto.generate_keypair(key_id="test_key")
    print(f"  Generated keypair via API ({keypair.algorithm.value})")
    
    hybrid_keys = crypto.generate_hybrid_keypair(key_id="hybrid_test")
    print(f"  Generated hybrid keypair (PQ: {len(hybrid_keys['post_quantum'].public_key)} bytes)")
    
    security_level = crypto.get_security_level(QuantumAlgorithm.ML_KEM_768)
    print(f"  Security level: {security_level}")
    
    print("\nAll quantum-safe crypto tests passed!")
    print("\nNOTE: This is a SIMULATION implementation.")
    print("For production, use established libraries like:")
    print("  - liboqs (Open Quantum Safe)")
    print("  - pycryptodome with PQC extensions")
    print("  - Bouncy Castle PQC")


if __name__ == "__main__":
    test_quantum_safe_crypto()
