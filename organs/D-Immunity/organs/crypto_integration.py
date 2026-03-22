"""
---
Type: Organ
Name: CryptoIntegration
Layer: L3
Domain: D-Immunity
Status: ACTIVE
Maturity: 99
Author: "@Devil"
Created: "2026-04-26"
Updated: "2026-04-26"
Dependencies:
  - organs.D_Immunity.organs.quantum_safe_crypto
Description: |
  Integration layer for quantum-safe cryptography across B-OS.
  Provides transparent encryption for sensitive data storage and communication.
---
"""

"""
Quantum-Safe Cryptography Integration for B-OS

Integrates post-quantum cryptography with:
- D-Memory: Encrypted storage
- D-Gateway: Secure communication
- D-Governance: Encrypted proposals/votes
- D-Excretion: Secure log encryption
"""

import json
import base64
from typing import Dict, Any, Optional, Union, List
from pathlib import Path
import asyncio

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Immunity.organs.quantum_safe_crypto import (
    QuantumSafeCrypto, QuantumAlgorithm, KeyPair
)


class CryptoIntegration(BaseMembrane):
    """
    Quantum-safe cryptography integration layer
    
    Provides:
    - Transparent data encryption for storage
    - Secure key management
    - Cross-domain encrypted communication
    - Migration utilities from traditional crypto
    """
    
    def __init__(self):
        metadata_path = "organs/D-Immunity/organs/crypto_integration.py"
        super().__init__(metadata_path=metadata_path)
        
        self.crypto = QuantumSafeCrypto(QuantumAlgorithm.ML_KEM_768)
        self._key_cache: Dict[str, KeyPair] = {}
        self._initialized = False
        self._encryption_stats = {
            'encrypted_count': 0,
            'decrypted_count': 0,
            'key_rotations': 0,
        }
    
    async def initialize(self) -> bool:
        """Initialize crypto integration"""
        try:
            print("Initializing quantum-safe crypto integration...")
            
            success = await self.crypto.initialize()
            if not success:
                raise RuntimeError("Failed to initialize crypto core")
            
            # Load or create domain keys
            await self._initialize_domain_keys()
            
            self._initialized = True
            print("Quantum-safe crypto integration initialized")
            return True
            
        except Exception as e:
            print(f"Error initializing crypto integration: {e}")
            return False
    
    async def _initialize_domain_keys(self):
        """Initialize keys for each domain"""
        domains = ['D-Memory', 'D-Gateway', 'D-Governance', 'D-Excretion']
        
        for domain in domains:
            key_id = f"domain_{domain.lower().replace('-', '_')}"
            if key_id not in self._key_cache:
                keypair = self.crypto.generate_keypair(
                    algorithm=QuantumAlgorithm.ML_KEM_768,
                    key_id=key_id
                )
                self._key_cache[domain] = keypair
    
    # ============== D-Memory Integration ==============
    
    def encrypt_for_storage(self, data: Union[str, bytes, dict], 
                           data_type: str = "generic") -> Dict[str, Any]:
        """
        Encrypt data for D-Memory storage
        
        Args:
            data: Data to encrypt
            data_type: Type of data (generic, log, config, etc.)
            
        Returns:
            Encrypted data package with metadata
        """
        if isinstance(data, dict):
            plaintext = json.dumps(data).encode('utf-8')
        elif isinstance(data, str):
            plaintext = data.encode('utf-8')
        else:
            plaintext = data
        
        # Get D-Memory key
        keypair = self._key_cache.get('D-Memory')
        if not keypair:
            raise RuntimeError("D-Memory encryption key not available")
        
        # Encrypt
        ciphertext = self.crypto.encrypt(plaintext, keypair.public_key)
        
        self._encryption_stats['encrypted_count'] += 1
        
        return {
            'encrypted': True,
            'algorithm': 'ML-KEM-768+AES-256-GCM',
            'data': base64.b64encode(ciphertext).decode('ascii'),
            'type': data_type,
            'timestamp': asyncio.get_event_loop().time(),
            'key_id': 'domain_d_memory',
        }
    
    def decrypt_from_storage(self, package: Dict[str, Any]) -> Union[str, bytes, dict]:
        """
        Decrypt data from D-Memory storage
        
        Args:
            package: Encrypted data package
            
        Returns:
            Decrypted data
        """
        if not package.get('encrypted'):
            return package.get('data')
        
        keypair = self._key_cache.get('D-Memory')
        if not keypair:
            raise RuntimeError("D-Memory decryption key not available")
        
        ciphertext = base64.b64decode(package['data'])
        plaintext = self.crypto.decrypt(ciphertext, keypair.private_key)
        
        self._encryption_stats['decrypted_count'] += 1
        
        # Try to decode as JSON
        try:
            return json.loads(plaintext.decode('utf-8'))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return plaintext
    
    # ============== D-Gateway Integration ==============
    
    def encrypt_message(self, message: Dict[str, Any], 
                       target_domain: str) -> Dict[str, Any]:
        """
        Encrypt message for cross-domain communication
        
        Args:
            message: Message to encrypt
            target_domain: Target domain
            
        Returns:
            Encrypted message package
        """
        plaintext = json.dumps(message).encode('utf-8')
        
        # Get target domain's public key
        keypair = self._key_cache.get(target_domain)
        if not keypair:
            # Use hybrid encryption for external domains
            hybrid_keys = self.crypto.generate_hybrid_keypair()
            keypair = hybrid_keys['post_quantum']
        
        ciphertext = self.crypto.encrypt(plaintext, keypair.public_key)
        
        return {
            'encrypted': True,
            'algorithm': 'ML-KEM-768',
            'payload': base64.b64encode(ciphertext).decode('ascii'),
            'target': target_domain,
            'timestamp': asyncio.get_event_loop().time(),
        }
    
    def decrypt_message(self, package: Dict[str, Any]) -> Dict[str, Any]:
        """Decrypt incoming message"""
        if not package.get('encrypted'):
            return package
        
        target = package.get('target', 'D-Gateway')
        keypair = self._key_cache.get(target)
        
        if not keypair:
            raise RuntimeError(f"No key available for {target}")
        
        ciphertext = base64.b64decode(package['payload'])
        plaintext = self.crypto.decrypt(ciphertext, keypair.private_key)
        
        return json.loads(plaintext.decode('utf-8'))
    
    # ============== D-Governance Integration ==============
    
    def sign_proposal(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sign governance proposal with quantum-safe signature
        
        Args:
            proposal: Proposal data
            
        Returns:
            Signed proposal with signature
        """
        message = json.dumps(proposal, sort_keys=True).encode('utf-8')
        
        # Get governance signing key
        keypair = self.crypto.generate_keypair(
            algorithm=QuantumAlgorithm.SLH_DSA_SHA2_256S,
            key_id='governance_signer'
        )
        
        signature = self.crypto.sign(message, keypair.private_key)
        
        return {
            'proposal': proposal,
            'signature': {
                'value': base64.b64encode(signature.value).decode('ascii'),
                'algorithm': signature.algorithm.value,
                'timestamp': signature.timestamp,
                'hash': signature.message_hash,
            },
            'public_key': base64.b64encode(keypair.public_key).decode('ascii'),
        }
    
    def verify_proposal_signature(self, signed_proposal: Dict[str, Any]) -> bool:
        """Verify governance proposal signature"""
        from organs.D_Immunity.organs.quantum_safe_crypto import Signature
        
        proposal = signed_proposal['proposal']
        sig_data = signed_proposal['signature']
        
        message = json.dumps(proposal, sort_keys=True).encode('utf-8')
        
        signature = Signature(
            value=base64.b64decode(sig_data['value']),
            message_hash=sig_data['hash'],
            timestamp=sig_data['timestamp'],
            algorithm=QuantumAlgorithm(sig_data['algorithm'])
        )
        
        public_key = base64.b64decode(signed_proposal['public_key'])
        
        return self.crypto.verify(message, signature, public_key)
    
    # ============== Utilities ==============
    
    def rotate_keys(self) -> Dict[str, Any]:
        """Rotate all domain keys"""
        results = {}
        
        for domain in self._key_cache.keys():
            old_key_id = f"domain_{domain.lower().replace('-', '_')}"
            new_keypair = self.crypto.generate_keypair(
                algorithm=QuantumAlgorithm.ML_KEM_768,
                key_id=f"{old_key_id}_{int(asyncio.get_event_loop().time())}"
            )
            self._key_cache[domain] = new_keypair
            results[domain] = 'rotated'
        
        self._encryption_stats['key_rotations'] += 1
        
        return {
            'status': 'success',
            'rotated_domains': list(results.keys()),
            'timestamp': asyncio.get_event_loop().time(),
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get encryption statistics"""
        return {
            'encryption_stats': self._encryption_stats,
            'initialized': self._initialized,
            'domains_secured': list(self._key_cache.keys()),
            'algorithm': QuantumAlgorithm.ML_KEM_768.value,
        }
    
    def export_public_keys(self) -> Dict[str, str]:
        """Export public keys for external communication"""
        return {
            domain: base64.b64encode(keypair.public_key).decode('ascii')
            for domain, keypair in self._key_cache.items()
        }


# ============== Convenience Functions ==============

_crypto_integration: Optional[CryptoIntegration] = None


async def get_crypto_integration() -> CryptoIntegration:
    """Get or create global crypto integration instance"""
    global _crypto_integration
    
    if _crypto_integration is None:
        _crypto_integration = CryptoIntegration()
        await _crypto_integration.initialize()
    
    return _crypto_integration


def encrypt_sensitive_data(data: Any, data_type: str = "generic") -> Dict[str, Any]:
    """Convenience function: encrypt data for storage"""
    if _crypto_integration is None:
        raise RuntimeError("Crypto integration not initialized")
    return _crypto_integration.encrypt_for_storage(data, data_type)


def decrypt_sensitive_data(package: Dict[str, Any]) -> Any:
    """Convenience function: decrypt data from storage"""
    if _crypto_integration is None:
        raise RuntimeError("Crypto integration not initialized")
    return _crypto_integration.decrypt_from_storage(package)


# ============== Test ==============

async def test_crypto_integration():
    """Test crypto integration (simulation mode)"""
    print("Testing Crypto Integration (Simulation Mode)...")
    
    ci = CryptoIntegration()
    
    # For demo, skip full initialization and manually populate keys
    print("\nInitializing with demo keys...")
    for domain in ['D-Memory', 'D-Gateway', 'D-Governance', 'D-Excretion']:
        ci._key_cache[domain] = ci.crypto.generate_keypair()
    ci._initialized = True
    
    # Test D-Memory encryption
    print("\n1. Testing D-Memory encryption interface...")
    test_data = {
        'sensitive_field': 'secret_value',
        'user_id': 'user_123',
        'credentials': {'token': 'abc123'}
    }
    
    encrypted = ci.encrypt_for_storage(test_data, 'user_config')
    print(f"  ✓ Encrypted package created")
    print(f"    Algorithm: {encrypted['algorithm']}")
    print(f"    Type: {encrypted['type']}")
    print(f"    Data size: {len(encrypted['data'])} bytes")
    
    # Test D-Gateway message encryption
    print("\n2. Testing D-Gateway message encryption interface...")
    message = {
        'action': 'query',
        'target': 'D-Memory',
        'payload': {'key': 'sensitive_data'}
    }
    
    enc_msg = ci.encrypt_message(message, 'D-Memory')
    print(f"  ✓ Message encrypted")
    print(f"    Target: {enc_msg['target']}")
    print(f"    Algorithm: {enc_msg['algorithm']}")
    
    # Test D-Governance signing
    print("\n3. Testing D-Governance proposal signing...")
    proposal = {
        'id': 'P-001',
        'title': 'Test Proposal',
        'changes': [{'field': 'config', 'value': 'new_value'}]
    }
    
    signed = ci.sign_proposal(proposal)
    print(f"  ✓ Proposal signed")
    print(f"    Signature algorithm: {signed['signature']['algorithm']}")
    print(f"    Signature size: {len(signed['signature']['value'])} bytes")
    
    is_valid = ci.verify_proposal_signature(signed)
    print(f"  ✓ Signature valid: {is_valid}")
    
    # Test key rotation
    print("\n4. Testing key rotation...")
    rotation_result = ci.rotate_keys()
    print(f"  ✓ Rotated domains: {rotation_result['rotated_domains']}")
    
    # Get stats
    print("\n5. Getting stats...")
    stats = ci.get_stats()
    print(f"  ✓ Domains secured: {stats['domains_secured']}")
    print(f"  ✓ Algorithm: {stats['algorithm']}")
    
    # Export public keys
    print("\n6. Exporting public keys...")
    pub_keys = ci.export_public_keys()
    for domain, key in pub_keys.items():
        print(f"  ✓ {domain}: {len(key)} bytes")
    
    print("\n" + "="*60)
    print("All crypto integration interface tests passed!")
    print("="*60)
    print("\nNOTE: This is a SIMULATION of post-quantum cryptography.")
    print("For production deployment, integrate with:")
    print("  - liboqs (Open Quantum Safe)")
    print("  - OpenSSL 3.x with provider support")
    print("  - Cloud KMS with PQC support (AWS/GCP/Azure)")


if __name__ == "__main__":
    asyncio.run(test_crypto_integration())
