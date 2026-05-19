"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Summary: Kademlia Routing Table for structured P2P node lookup.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Kademlia ≡ Module
# 内涵 ≝ {Kademlia}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Kademlia)}
# 功能 ⊢ {Init_Kademlia, Execute_Kademlia, Validate_Kademlia}
# =============================================================================


import hashlib


class KNode:
    def __init__(self, node_id: str, ip: str, port: int):
        self.node_id = node_id
        self.ip = ip
        self.port = port
        self.id_int = int(hashlib.sha1(node_id.encode()).hexdigest(), 16)


class KademliaRoutingTable:
    """[PB-5] 实现基于 XOR 距离的 Kademlia 路由表。"""

    def __init__(self, local_node_id: str, k: int = 20):
        self.local_node_id = local_node_id
        self.local_id_int = int(hashlib.sha1(local_node_id.encode()).hexdigest(), 16)
        self.k = k
        self.buckets = [[] for _ in range(160)]  # SHA-1 160 bits

    def _xor_distance(self, id1: int, id2: int) -> int:
        return id1 ^ id2

    def add_node(self, node: KNode):
        if node.node_id == self.local_node_id:
            return
        distance = self._xor_distance(self.local_id_int, node.id_int)
        bucket_index = distance.bit_length() - 1
        if bucket_index < 0:
            bucket_index = 0

        bucket = self.buckets[bucket_index]
        # 简化逻辑：如果不在桶里且桶未满，则添加
        if not any(n.node_id == node.node_id for n in bucket):
            if len(bucket) < self.k:
                bucket.append(node)

    def find_nearest_nodes(self, target_id: str, count: int = 10) -> list[KNode]:
        target_int = int(hashlib.sha1(target_id.encode()).hexdigest(), 16)
        all_nodes = [node for bucket in self.buckets for node in bucket]
        all_nodes.sort(key=lambda n: self._xor_distance(n.id_int, target_int))
        return all_nodes[:count]
