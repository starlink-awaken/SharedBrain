"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Constraint: "Must verify NKSTaskPlanner functionality"
Summary: 'Unit tests for Enhanced NKS Task Planner'
Tags:
- test
- nks
- task-planning
---
"""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

# Verify module can be parsed
import ast


def test_module_syntax():
    """Test that the module has valid Python syntax."""
    planner_path = Path(__file__).parent.parent.parent / "organs" / "nks_task_planner.py"
    with open(planner_path) as f:
        source = f.read()
    
    # Should parse without errors
    tree = ast.parse(source)
    
    # Count key classes
    classes = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
    
    assert "NKSTaskPlanner" in classes
    assert "TaskPlan" in classes
    assert "SafetyReport" in classes
    assert "TaskAnalysis" in classes
    assert "AgentContext" in classes
    
    print("✅ Module syntax test passed")


def test_dataclass_definitions():
    """Test that all dataclasses are properly defined."""
    planner_path = Path(__file__).parent.parent.parent / "organs" / "nks_task_planner.py"
    with open(planner_path) as f:
        source = f.read()
    
    tree = ast.parse(source)
    
    # Find dataclass decorators
    dataclass_names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            for decorator in node.decorator_list:
                if isinstance(decorator, ast.Name) and decorator.id == "dataclass":
                    dataclass_names.append(node.name)
    
    assert "SafetyReport" in dataclass_names
    assert "TaskPlan" in dataclass_names
    assert "TaskAnalysis" in dataclass_names
    assert "AgentContext" in dataclass_names
    
    print("✅ Dataclass definitions test passed")


def test_key_methods_exist():
    """Test that all key methods are defined."""
    planner_path = Path(__file__).parent.parent.parent / "organs" / "nks_task_planner.py"
    with open(planner_path) as f:
        source = f.read()
    
    tree = ast.parse(source)
    
    methods = [node.name for node in ast.walk(tree) 
               if isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef)]
    
    key_methods = [
        "plan_modification_task",
        "select_workers_for_task",
        "get_execution_order",
        "validate_task_safety",
        "extract_knowledge_post_task",
        "analyze_task",
        "select_tests_for_task",
        "determine_execution_strategy",
        "get_agent_context",
        "ping",
        "get_stats",
    ]
    
    for method in key_methods:
        assert method in methods, f"Missing method: {method}"
    
    print("✅ Key methods test passed")


def test_bos_uri_handlers_exist():
    """Test that all BOS-URI handlers are defined."""
    planner_path = Path(__file__).parent.parent.parent / "organs" / "nks_task_planner.py"
    with open(planner_path) as f:
        source = f.read()
    
    tree = ast.parse(source)
    
    methods = [node.name for node in ast.walk(tree) 
               if isinstance(node, ast.FunctionDef)]
    
    handlers = [
        "_handle_plan",
        "_handle_analyze_task",
        "_handle_suggest_agents",
        "_handle_select_tests",
        "_handle_get_context",
        "_handle_determine_strategy",
        "_handle_execution_order",
        "_handle_validate",
        "_handle_extract_knowledge",
    ]
    
    for handler in handlers:
        assert handler in methods, f"Missing handler: {handler}"
    
    print("✅ BOS-URI handlers test passed")


def test_bos_uri_actions_dict():
    """Test that BOS_URI_ACTIONS mapping is complete."""
    planner_path = Path(__file__).parent.parent.parent / "organs" / "nks_task_planner.py"
    with open(planner_path) as f:
        source = f.read()
    
    # Check for BOS_URI_ACTIONS definition
    assert "BOS_URI_ACTIONS" in source
    
    # Check for key actions (with either single or double quotes)
    actions = ["plan", "validate", "execution_order", "extract_knowledge"]
    for action in actions:
        assert f'"{action}"' in source or f"'{action}'" in source, f"Missing BOS-URI action: {action}"
    
    print("✅ BOS_URI_ACTIONS test passed")


def test_yaml_frontmatter():
    """Test that YAML frontmatter is present."""
    planner_path = Path(__file__).parent.parent.parent / "organs" / "nks_task_planner.py"
    with open(planner_path) as f:
        source = f.read()
    
    # Check for YAML frontmatter (inside docstring, so check first 1000 chars)
    assert '---' in source[:1000]
    assert "Type: Organ" in source
    assert "Version: 2.0.0" in source
    assert "NKS Task Planner" in source
    
    print("✅ YAML frontmatter test passed")


def test_integration_points():
    """Test that all integration points are present."""
    planner_path = Path(__file__).parent.parent.parent / "organs" / "nks_task_planner.py"
    with open(planner_path) as f:
        source = f.read()
    
    # Check for NKS integration
    assert "ImpactAnalyzer" in source
    assert "GraphQueryEngine" in source
    assert "GraphStore" in source
    
    # Check for CapabilityRegistry integration
    assert "CapabilityRegistry" in source
    
    # Check for BaseMembrane inheritance
    assert "BaseMembrane" in source
    
    # Check for EU deduction
    assert "_deduct_metabolic_tax" in source
    
    print("✅ Integration points test passed")


def test_documentation_strings():
    """Test that key methods have documentation."""
    planner_path = Path(__file__).parent.parent.parent / "organs" / "nks_task_planner.py"
    with open(planner_path) as f:
        source = f.read()
    
    tree = ast.parse(source)
    
    # Find NKSTaskPlanner class
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "NKSTaskPlanner":
            # Check that class has docstring
            assert ast.get_docstring(node) is not None
            
            # Check key methods have docstrings
            method_names = ["plan_modification_task", "select_workers_for_task", 
                          "get_execution_order", "validate_task_safety"]
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name in method_names:
                    assert ast.get_docstring(item) is not None, f"Missing docstring for {item.name}"
    
    print("✅ Documentation strings test passed")


if __name__ == "__main__":
    test_module_syntax()
    test_dataclass_definitions()
    test_key_methods_exist()
    test_bos_uri_handlers_exist()
    test_bos_uri_actions_dict()
    test_yaml_frontmatter()
    test_integration_points()
    test_documentation_strings()
    print()
    print("=" * 50)
    print("✅ All NKS Task Planner tests passed!")
    print("=" * 50)
