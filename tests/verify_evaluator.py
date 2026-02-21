import sys
sys.path.append('08-infrastructure/02-systems/governance/constraints/engine')

from evaluator import RuleEvaluator
from pathlib import Path
import pytest
from unittest.mock import MagicMock

class MockEdge:
    def __init__(self, type=None, source=None, target=None, source_layer=None):
        self.type = type
        self.source = source
        self.target = target
        self.source_layer = source_layer

class MockNode:
    def __init__(self, id=None, metadata=None):
        self.id = id
        self.metadata = metadata or {}

def test_check_derivation_missing_source():
    mock_loader = MagicMock()
    mock_loader.get_edges.return_value = []  # No derivation edges
    evaluator = RuleEvaluator(Path('/tmp'), graph_loader=mock_loader)
    rule = {'id': 'test_derivation', 'name': 'Test Derivation', 'severity': 'high'}; violations = evaluator._check_derivation(rule, 'node1')
    assert len(violations) == 1
    assert 'missing' in violations[0].message.lower()

def test_check_bootstrap_self_reference():
    mock_loader = MagicMock()
    mock_node = MockNode(id='node1')
    mock_loader.get_nodes.return_value = [mock_node]
    mock_edge = MockEdge(source='node1', target='node1')
    mock_loader.get_edges.return_value = [mock_edge]
    evaluator = RuleEvaluator(Path('/tmp'), graph_loader=mock_loader)
    rule = {'id': 'test_bootstrap', 'name': 'Test Bootstrap', 'severity': 'medium'}; violations = evaluator._check_bootstrap(rule)
    assert len(violations) == 1
    assert 'self-reference' in violations[0].message.lower()

def test_check_coverage_low():
    mock_loader = MagicMock()
    mock_nodes = [MockNode(id='node1'), MockNode(id='node2'), MockNode(id='node3'), MockNode(id='node4'), MockNode(id='node5')]
    mock_loader.get_nodes.return_value = mock_nodes
    # Only 2 edges for 5 nodes, coverage 0.4 < 0.8
    mock_edges = []
    mock_loader.get_edges.return_value = mock_edges
    evaluator = RuleEvaluator(Path('/tmp'), graph_loader=mock_loader)
    rule = {'id': 'test_coverage', 'name': 'Test Coverage', 'severity': 'medium'}; violations = evaluator._check_coverage(rule)
    assert len(violations) == 1
    assert 'below threshold' in violations[0].message.lower()

def test_check_exemption_missing_reason():
    mock_loader = MagicMock()
    mock_node = MockNode(metadata={'exempted': True})  # exempted but no reason
    mock_loader.get_node.return_value = mock_node
    evaluator = RuleEvaluator(Path('/tmp'), graph_loader=mock_loader)
    rule = {'id': 'test_exemption', 'name': 'Test Exemption', 'severity': 'medium'}; violations = evaluator._check_exemption(rule, 'node1')
    assert len(violations) == 1
    assert 'missing' in violations[0].message.lower()
