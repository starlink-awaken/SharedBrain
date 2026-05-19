from __future__ import annotations

"""
---
Type: Test
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Unit tests for DistributedStateMgmt.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test State Mgmt Distributed ≡ Test
# 内涵 ≝ {Test, State, Mgmt, Distributed}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestStateMgmtDistributed)}
# 功能 ⊢ {Test_State, State_Mgmt, Mgmt_Init}
# =============================================================================



from nucleus.Z_Microkernel.organs.state_mgmt_distributed import (
    DistributedStateMgmt,
    NodeRole,
)


class TestDistributedStateMgmtInit:
    """Test initialization."""

    def test_default_role_is_follower(self):
        """Node should start as follower."""
        mgmt = DistributedStateMgmt(':memory:')

        assert mgmt._role == NodeRole.FOLLOWER
        assert not mgmt.is_leader
        mgmt.close()

    def test_node_id_assigned(self):
        """Node ID should be assigned."""
        mgmt = DistributedStateMgmt(':memory:', node_id='test-node')

        assert mgmt._node_id == 'test-node'
        mgmt.close()


class TestLeaderElection:
    """Test leader/follower transitions."""

    def test_become_leader(self):
        """Can promote to leader."""
        mgmt = DistributedStateMgmt(':memory:')

        mgmt.become_leader()

        assert mgmt.is_leader
        assert mgmt._role == NodeRole.LEADER
        mgmt.close()


class TestClusterStatus:
    """Test cluster status reporting."""

    def test_status_includes_node_info(self):
        """Status should include node information."""
        mgmt = DistributedStateMgmt(':memory:', node_id='test')

        status = mgmt.get_cluster_status()

        assert status['node_id'] == 'test'
        mgmt.close()
