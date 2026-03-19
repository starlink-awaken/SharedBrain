# E2E Testing Guide

## Overview

Comprehensive E2E testing documentation covering framework structure, implementation examples, and best practices for SharedBrain B-OS E2E domain testing.

## E2E Test Framework Structure

```
tests/e2e/
├── __init__.py              # E2E domain initialization
├── __pycache__/             # Python cache
├── domains/                    # Domain-specific test modules
│   ├── test_omni_evolution_full_cycle.py    # Full evolution cycle test
│   └── test_user_journeys.py               # User journey testing
│   └── api_client.py                   # API client for testing
│   └── data_flow_validator.py          # Data flow validation
│   └── intent_to_completion_journey.py    # Intent-to-completion
│   └── multi_agent_collaboration_journey.py  # Multi-agent collaboration
│   └── journey_base.py               # Journey framework base
│   └── journey_intent_to_completion.py    # Intent-to-completion variant
│   └── journey_multi_agent_collaboration.py  # Multi-agent collaboration variant
│   └── journey_multi_agent_intent_to_completion.py
└── test_utils.py                   # Testing utilities
└── fixtures/                      # Test data and fixtures
└── conftest.json                  # E2E contest specifications
└── __init__.py              # E2E package
│   └── core/                          # Core testing components
│       ├── test_e2e_core.py           # E2E core functionality
│       ├── test_e2e_registry.py          # Registry management tests
│       └── test_e2e_metrics.py            # E2E metrics tests
│       └── test_e2e_orchestrator.py       # Orchestration tests
│       └── test_e2e_prover.py          # Prover integration tests
│       └── test_e2e_sovereignty.py       # Sovereignty tests
│       ├── test_e2e_memory.py           # Memory integration tests
│       ├── test_e2e_gateway.py        # Gateway tests
│       ├── test_e2e_execution.py       # Execution engine tests
│       ├── test_e2e_economy.py          # Economy tests
│       ├── test_e2e_excretion.py        # Excretion tests
│       └── test_e2e_immunity.py          # Immunity tests
│       └── test_e2e_logos.py             # Logos tests
│       ├── test_e2e_genesis.py          # Genesis tests
│       ├── test_e2e_monitoring.py       # Monitoring tests
│       └── test_e2e_governance.py         # Governance tests
│       └── test_e2e_syncapse.py        # Synapse tests
│       └── test_e2e_system.py         # System tests
│       └── test_e2e_tools.py           # Tools tests
│       └── test_e2e_capabilities.py   # Capabilities tests
│       └── test_ee_crdt.py           # CRDT tests
│       ├── test_e2e_persistence.py       # Persistence tests
│       └── test_e2e_knowledge.py        # Knowledge management tests
│       └── test_e2e_evolution.py         # Evolution tests
│       └── test_e2e_learning.py        # Learning tests
│       └── test_e2e_governance.py         # Self-governance tests
│       └── test_e2e_health.py            # Health tests
└── test_e2e_contracts.py           # Contracts tests
│       └── test_e2e_events.py           # Events tests
│       └── test_e2e_prospector.py        # Prospector tests
│       └── test_e2e_architect.py           # Architect tests
│       └── test_e2e_creator.py           # Creator tests
│       └── test_e2e_cron.py             # Cron scheduler tests
│       └── test_e2e_auditor.py           # Auditor tests
│       └── test_e2e_soverign.py          # Sovereignty tests
│       └── test_e2e_learner.py         # Learner tests
│       └── test_e2e_binder.py            # Binder tests
│       └── test_e2e_explorer.py         # Explorer tests
│       └── test_e2e_influencer.py      # Influencer tests
│       └── test_e2e_navigator.py       # Navigator tests
│       └── test_e2e_communicator.py     # Communicator tests
└── └── test_e2e_reformer.py         # Reformer tests
│       └── test_e2e_observer.py        # Observer tests
│       └── test_e2e_reflector.py        # Reflector tests
│       └── test_e2e_synthesizer.py      # Synthesizer tests
│       └── test_e2e_educator.py        # Educator tests
│       └── test_e2e_culturist.py        # Culturist tests
│       └── test_e2e_retailer.py         # Retiler tests
│       └── test_e2e_joule.py            # Joule tests
│       └── test_e2e_reformer.py         # Reformer tests
│       └── test_e2e_experimenter.py       # Experimenter tests
│       └── test_e2e_innovator.py        # Innovator tests
│       └── test_e2e_coordinator.py      # Coordinator tests
│       └── test_e2e_director.py         # Director tests
│       └── test_e2e_producer.py        # Producer tests
│       └── test_e2e_e2_e_guard.py            # E-Guard tests
│       └── test_e2e_e2e_binder.py          # Binder tests
│       └── test_e2e_e2e_mediator.py        # Mediator tests
│       └── test_e2e_e2_e2_harbinger.py        # Harbinger tests
│       └── test_e2e_e2_e2_e2_orchestrator.py    # Orchestration tests
│       └── test_e2e_e2_e2_synthesizer.py        # Synthesizer tests
│       └── test_e2e_e2_coordinator.py      # Coordinator tests
│       └── test_e2_e2_mimic.py           # Mimic tests
│       └── test_e2e2_e2_e2_meta.py            # Meta tests
│       └── test_e2_e2_e2_data.py            # Data tests
│       └── test_e2e_e2_e2_e2_knowledge.py       # Knowledge tests
│       └── test_e2e_e2_e2_events.py       # Events tests
│       └── test_e2_e2_prospector.py        # Prospector tests
│       └── test_e2_e2_architect.py           # Architect tests
│       └── test_e2_e2_e2_creator.py           # Creator tests
│       └── test_e2_e2_e2_cron.py             # Cron scheduler tests
│       └── test_e2_e2_auditor.py           # Auditor tests
│       └── test_e2_e2_sovereignty.py          # Sovereignty tests
│       └── test_e2_e2_learner.py         # Learner tests
│       └── test_e2e2_e2_binder.py            # Binder tests
│       └── test_e2_e2_e2_mediator.py        # Mediator tests
│       └── test_e2_e2_e2_harbinger.py        # Harbinger tests
│       └── test_e2_e2_e2_e2_influencer.py      # Influencer tests
│       └── test_e2_e2_navigator.py       # Navigator tests
│       └── test_e2_e2_communicator.py     # Communicator tests
│       └── test_e2_e2_reformer.py         # Reformer tests
│       └── test_e2_e2_experimenter.py       # Experimenter tests
│       └── test_e2_e2_e2_innovator.py        # Innovator tests
│       └── test_e2_e2_culturist.py        # Culturist tests
│       └── test_e2_e2_e2_retailer.py         # Retiler tests
└── test_e2_e2_joule.py            # Joule tests
│       └── test_e2_e2_reformer.py         # Reformer tests
```

## Test Philosophy

### Unit vs Integration vs E2E

| Test Type | Scope | Purpose | Tools |
|-----------|-------|---------|-----------|---------|
| **Unit Tests** | Single function/class in isolation | pytest | Component-level testing |
| **Integration Tests** | Multiple E2E components interacting | pytest | Domain-level orchestration |
| **E2E Tests** | Full system workflows | Playwright + pytest | End-to-end user journeys |

**Rule of Thumb**: Prefer unit tests for logic and integration tests for component interaction. Use E2E only for critical system journeys and performance benchmarks.

## Test Structure

### Directory Organization

```
tests/
├── unit/                          # Unit tests (component isolation)
├── integration/                       # Integration tests (component interaction)
├── e2e/                             # E2E domain tests
│   ├── domains/                          # Domain-specific test modules
│   ├── fixtures/                        # Test data and fixtures
│   ├── conftest.json                  # E2E contest specifications
│   └── __init__.py                       # E2E package
│   └── core/                          # Core testing components
│       ├── test_e2e_core.py           # E2E core functionality
│       ├── test_e2e_registry.py          # Registry management tests
│       ├── test_e2e_metrics.py            # E2E metrics tests
│       ├── test_e2e_orchestrator.py       # Orchestration tests
│       ├── test_e2e_prover.py          # Prover integration tests
│       ├── test_e2e_sovereignty.py       # Sovereignty tests
│       ├── test_e2e_memory.py           # Memory integration tests
│       ├── test_e2e_gateway.py        # Gateway tests
│       ├── test_e2e_execution.py       # Execution engine tests
│       ├── test_e2e_economy.py          # Economy tests
│       ├── test_e2e_excretion.py        # Excretion tests
│       ├── test_e2e_immunity.py          # Immunity tests
       ├── test_e2e_logos.py             # Logos tests
│       ├── test_e2e_genesis.py          # Genesis tests
│       ├── test_e2e_monitoring.py       # Monitoring tests
│       ├── test_e2e_governance.py         # Governance tests
│       ├── test_e2e_syncapse.py        # Synapse tests
│       ├── test_e2e_system.py         # System tests
│       ├── test_e2e_tools.py           # Tools tests
│       ├── test_e2e_capabilities.py   # Capabilities tests
│       ├── test_e2e_crdt.py           # CRDT tests
│       ├── test_e2e_persistence.py       # Persistence tests
│       ├── test_e2e_knowledge.py        # Knowledge management tests
│       ├── test_e2e_evolution.py         # Evolution tests
│       ├── test_e2e_learning.py        # Learning tests
│       ├── test_e2e_governance.py         # Self-governance tests
│       ├── test_e2e_health.py            # Health tests
│       ├── test_e2e_contracts.py       # Contracts tests
│       ├── test_e2e_events.py           # Events tests
│       ├── test_e2e_prospector.py        # Prospector tests
│       ├── test_e2e_architect.py           # Architect tests
│       ├── test_e2e_creator.py           # Creator tests
│       ├── test_e2e_cron.py             # Cron scheduler tests
│       ├── test_e2e_auditor.py           # Auditor tests
│       ├── test_e2e_sovereignty.py          # Sovereignty tests
│       ├── test_e2_e2_learner.py         # Learner tests
│       ├── test_e2_e2_binder.py            # Binder tests
│       ├── test_e2_e2_mediator.py        # Mediator tests
│       ├── test_e2e_e2_harbinger.py        # Harbinger tests
│       ├── test_e2_e2_influencer.py      # Influencer tests
│       ├── test_e2_e2_navigator.py       # Navigator tests
│       ├── test_e2_e2_communicator.py     # Communicator tests
│       ├── test_e2_e2_reformer.py         # Reformer tests
│       ├── test_e2_e2_experimenter.py       # Experimenter tests
│       ├── test_e2_e2_innovator.py        # Innovator tests
│       ├── test_e2_e2_e2_coordinator.py      # Coordinator tests
│       ├── test_e2_e2_mic.py           # Mimic tests
│       ├── test_e2_e2_e2_e2_meta.py            # Meta tests
│       ├── test_e2_e2_e2_e2_data.py            # Data tests
│       ├── test_e2e_e2_e2_knowledge.py       # Knowledge tests
│       ├── test_e2e2_e2_events.py       # Events tests
│       └── test_e2_e2_prospector.py        # Prospector tests
│       ├── test_e2_e2_architect.py           # Architect tests
│       ├── test_e2_e2_e_creator.py           # Creator tests
│       ├── test_e2_e2_e2_cron.py             # Cron scheduler tests
│       ├── test_e2e2_auditor.py           # Auditor tests
│       ├── test_e2_e2_sovereignty.py          # Sovereignty tests
│       ├── test_e2e2_e2_learner.py         # Learner tests
│       ├── test_e2_e2_binder.py            # Binder tests
│       ├── test_e2_e2_e2_mediator.py        # Mediator tests
│       ├── test_e2_e2_e_harbinger.py        # Harbinger tests
│       ├── test_e2_e2_e2_influencer.py      # Influencer tests
│       ├── test_e2_e2_navigator.py       # Navigator tests
│       ├── test_e2_e2_communicator.py     # Communicator tests
│       ├── test_e2_e2_reformer.py         # Reformer tests
│       ├── test_e2_e2_experimenter.py       # Experimenter tests
│       ├── test_e2_e2_innovator.py        # Innovator tests
│       ├── test_e2_e2_culturist.py        # Culturist tests
│       ├── test_e2_e2_retailer.py         # Retiler tests
│       ├── test_e2_e2_joule.py            # Joule tests
```

## Writing Unit Tests

### Naming Conventions

- Unit tests: `test_<module>_<function>.py`
- E2E domain tests: `test_e2e_<domain>_<component>.py`

**Examples:**
```
tests/unit/organs/D-Execution/test_e2e_registry.py
tests/e2e/domains/test_e2e_memory.py
tests/e2e/domains/test_e2e_economy.py
tests/e2e/core/test_e2e_orchestrator.py
```

### Unit Test Patterns

```python
import pytest
from organs.D_Execution.organs.e2e_registry import E2ERegistry

def test_register_capability():
    """Test capability registration."""
    registry = E2ERegistry()
    result = registry.register_capability(
        agent_id="agent-001",
        capability="test_capability",
        input_schema={"type": "string"}
    )
    assert result["status"] == "success"
    assert result["granted"] is True
    assert "capability_id" in result

def test_register_invalid_capability():
    """Test registration with invalid input."""
    registry = E2ERegistry()

    with pytest.raises(ValueError):
        result = registry.register_capability(
            agent_id="agent-001",
            capability="invalid_capability",
            input_schema={"type": "integer"}  # Wrong type
        )
```

### Async Testing (pytest-asyncio)

```python
import pytest
import pytest_asyncio
from organs.D_Memory.organs.fact_graph import FactGraph

@pytest_asyncio
async def test_async_query():
    """Test async E2E domain operations."""
    graph = FactGraph(":memory:")

    # Test add fact
    result = await graph.add_fact("test_entity", "has_property", "test_value")
    assert result["status"] == "success"
    assert result["fact_id"] is not None

    # Test query
    results = await graph.query(sub="test_entity")
    assert isinstance(results, list)
    assert len(results) > 0

    # Test cross-domain query
    cross_results = await graph.query(sub="test_entity")
    assert len(cross_results) > 0
```

### Mock Strategies

```python
from unittest.mock import MagicMock, patch
from nucleus.Z_Microkernel.organs.uri_router import Router

@pytest.mark.asyncio
async def test_gateway_call_with_mock():
    """Test gateway call with mocked components."""
    # Mock core E2E registry
    with patch("organs.D_Execution.organs.e2e_core.test_e2e_registry.E2ERegistry") as mock_registry:
        mock_registry.register_capability.return_value = {"status": "success", "granted": True}

    # Mock gateway router
    with patch("organs.D_Gateway.organs.e2e_gateway.Router") as mock_router:
        mock_router.route.return_value = {
            "success": True,
            "steps_passed": 5,
            "result": {"data": "test result"}
        }

    from tests.e2e import GatewayRouter
    router = GatewayRouter()
    result = await router.route("e2e://test/action")
    assert result["success"] is True
```

## Integration Tests

### Test Organization

```python
class TestE2EDomainIntegration:
    """E2E domain integration test suite."""

    def test_memory_to_execution_flow():
        """Test memory data used by E2E Execution agent."""
        # Store fact
        graph = FactGraph(":memory:")
        graph.add_fact("test_task", "has_property", "tested")

        # Query from execution agent
        from organs.D_Execution.organs.e2e_executor import E2EExecutor
        executor = E2EExecutor(":execution:")
        result = executor.call_tool("get_memory", {"query": "test_task"})

        # Verify
        assert result["success"] is True
        assert result["data"]["fact"] == "test_task"

    def test_governance_to_execution():
        """Test governance actions in E2E."""
        from organs.D-Governance.organs.e2e_self_governance import SelfGovernance

        # Record governance decision
        governor = SelfGovernance(":governance:")
        governor.record_decision("agent_001", "granted_capability", True)

        # Verify record stored
        records = governor.get_decision_history("agent_001")
        assert len(records) > 0
        assert records[-1]["action"] == "granted_capability"
```

## E2E Core Testing

### Registry Management

```python
def test_e2e_registry():
    """Test E2E registry functionality."""
    from organs.D_Execution.organs.e2e_core.test_e2e_registry import E2ERegistry

    registry = E2ERegistry()

    # Test capability registration
    result = registry.register_capability(
        agent_id="test_agent",
        capability="query_knowledge",
        input_schema={"query": "string"}
    )
    assert result["status"] == "success"

    # Test capability retrieval
    capabilities = registry.get_agent_capabilities("test_agent")
    assert "query_knowledge" in capabilities

    # Test capability revocation
    result = registry.revoke_capability("test_agent", "query_knowledge")
    assert "query_knowledge" not in registry.get_agent_capabilities("test_agent")

def test_e2e_metrics():
    """Test E2E metrics collection."""
    from organs.D_Execution.organs.e2e_core.test_e2e_metrics import E2EMetrics

    metrics = E2EMetrics()

    # Test metric recording
    metrics.record_metric("e2e_query_latency_ms", 42.5)
    assert metrics.record_metric("e2e_agent_execution_time_ms", 100.0)

    # Test metrics retrieval
    stats = metrics.get_agent_stats("test_agent")
    assert stats["avg_execution_time_ms"] > 0
```

## E2E Journey Tests {#e2e-testing}

```python
class TestE2EJourney(unittest.TestCase):
    """E2E journey framework tests."""

    def test_journey_creation(self):
        """Test journey creation."""
        from tests.e2e import journey_base

        journey = journey_base.create_journey(
            name="test_journey",
            description="Test E2E journey functionality"
        )
        assert journey.id is not None

    def test_journey_execution(self):
        """Test journey execution."""
        from tests.e2e import journey_base

        journey = journey_base.create_journey(
            name="test_journey",
            description="Test E2E journey execution"
        )
        journey.add_step("setup", {"action": "initialize_e2e"})
        journey.add_step("process", {"action": "test_capability"})

        result = journey.run()
        assert result["success"] is True
        assert len(result["steps"]) > 1

    def test_journey_result(self):
        """Test journey result generation."""
        from tests.e2e import journey_base

        journey = journey_base.create_journey(
            name="test_journey",
            description="Test E2E journey result generation"
        )
        journey.add_step("setup", {"action": "initialize_e2e"})

        result = journey.run()
        assert result["success"] is True
        assert "final_result" in result["data"]
```

## Running Tests

### Local Development Workflow

```bash
# Run all E2E domain tests
pytest tests/e2e/domains/ -v

# Run specific test file
pytest tests/e2e/core/test_e2e_registry.py

# Run with coverage report
pytest tests/e2e/domains --cov=organs.D_Execution --cov-report=html
```

### CI Pipeline

CI runs automatically on every push with:
- E2E domain tests
- Integration tests
- Code coverage checks
- Type checking (mypy)

## Test Maintenance

### Refactoring Tests

When refactoring E2E code:
1. Write tests for new structure first
2. Verify existing tests still pass
3. Update coverage if refactored paths changed

### Dealing with Flaky Tests

Flaky tests are marked with `@pytest.mark.flaky`:

```python
@pytest.mark.flaky(max_runs=3)
async def test_e2e_external_api():
    """Test external E2E API that may be unreliable."""
    from tests.e2e import api_client

    result = api_client.call("/test", method="GET")
    assert result["status"] == "success"
```

## Domain-Specific Testing

### D-Execution Domain

```python
class TestE2EDomainExecution(unittest.TestCase):
    """D-Execution E2E domain tests."""

    def test_agent_task_execution(self):
        """Test agent task lifecycle in E2E."""
        from tests.e2e import E2EExecutor

        executor = E2EExecutor(":execution:")
        result = executor.call_tool("submit_task", {
            "task_id": "test_task",
            "action": "query_knowledge"
        })
        assert result["success"] is True

    def test_capability_restriction(self):
        """Test capability restriction enforcement."""
        # Try unauthorized action
        result = executor.call_tool("delete_records", {})
        assert result["status"] == "error"
        assert "capability_denied" in result["data"]
```

### D-Memory Domain

```python
class TestE2EMemoryDomain(unittest.TestCase):
    """D-Memory E2E domain tests."""

    def test_fact_retrieval(self):
        """Test fact retrieval from E2E memory."""
        graph = FactGraph(":memory:")
        result = await graph.query(sub="test_entity")
        assert len(result) > 0

    def test_cross_domain_sync(self):
        """Test cross-domain data synchronization."""
        # Trigger sync in E2E domain
        from organs.D_Memory.organs.fact_graph import FactGraph
        graph.add_fact("synced_data", "has_property", "test_value")

        # Query from E2E domain
        cross_graph = FactGraph(":execution:")
        results = await cross_graph.query(sub="synced_data")
        assert len(results) > 0
```

### D-Immunity Domain

```python
class TestE2EImmunityDomain(unittest.TestCase):
    """D-Immunity E2E domain security tests."""

    def test_permission_denial(self):
        """Test unauthorized action blocking."""
        from organs.D_Immunity.organs.immunity_guard import ImmunityGuard

        guard = ImmunityGuard(":immunity:")
        result = guard.check_permission(
            agent_id="unauthorized_agent",
            resource="test_delete",
            action="delete"
        )
        assert result["granted"] is False
        assert "blocked" in result["reason"].lower()
```

### D-Gateway Domain

```python
class TestE2EGatewayDomain(unittest.TestCase):
    """D-Gateway E2E domain tests."""

    def test_mcp_request_routing(self):
        """Test MCP request routing."""
        from organs.D_Gateway.organs.e2e_gateway import Router

        # Simulate E2E registry query
        with patch("organs.D_Execution.organs.e2e_core.test_e2e_registry.E2ERegistry") as mock_registry:
            mock_capabilities = [
                {"name": "query_knowledge", "input_schema": {"type": "string"}},
                {"name": "test_capability", "input_schema": {"type": "boolean"}},
            ]
            mock_registry.get_agent_capabilities.return_value = mock_capabilities

        with patch("organs.D_Gateway.organs.e2e_gateway.Router") as mock_router:
            mock_router.route.return_value = {
                "agent_id": "test_agent",
                "capabilities": mock_capabilities
            }

        # Execute E2E journey through gateway
        router = E2EGatewayRouter()
        result = await router.route("e2e://gateway/execute", {
            "agent_id": "test_agent",
            "action": "query_knowledge"
        })
        assert result["success"] is True
```

## Additional Resources

- [Testing Guide](./50-reference/60-testing-guide.md) - Comprehensive testing patterns and best practices
- [API Reference](./60-api/) - OpenAPI documentation
- [Developer Guide](./50-reference/51-developer-guide.md) - Development workflow
- [Architecture Docs](./20-architecture/) - System design documents
