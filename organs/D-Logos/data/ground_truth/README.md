---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for README.md'
Tags:
- auto-metadata
Authority: organs/D-Logos/AGENTS.md
---

# Ground Truth Annotation Format

This directory contains ground truth annotations for validating D-Logos APIs.

## Files

- `ground_truth.json` - Ground truth annotations (25 APIs)
- `schema.json` - JSON Schema for annotation format

## Usage

### CLI

```bash
cd D-Logos
python organs/cli.py meta-validate --ground-truth data/ground_truth/ground_truth.json --benchmark tiny
```

### Python API

```python
from pathlib import Path
from meta_validate import MetaValidateEngine

engine = MetaValidateEngine(Path("."))
engine.load_ground_truth_from_file(Path("data/ground_truth/ground_truth.json"))
result = engine.validate_against_ground_truth()
print(f"Accuracy: {result['accuracy']:.1%}")
```

## Annotation Format

See `schema.json` for the complete JSON Schema definition.

### Required Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique identifier |
| `project` | string | Project name |
| `version` | string | Project version |
| `timestamp` | number | Unix timestamp |
| `annotations` | array | Array of API annotations |
| `source` | string | Source type: human_audit, benchmark, synthetic |

### Annotation Fields

| Field | Type | Description |
|-------|------|-------------|
| `api_name` | string | Name of the API/method |
| `module` | string | Module path |
| `class_name` | string | Class name (empty for functions) |
| `signature` | string | Function/method signature |
| `description` | string | Human-readable description |
| `expected_behavior` | object | Expected behavior |
| `validation_criteria` | object | Validation criteria |
| `test_cases` | array | Optional test cases |

## Statistics

- Total APIs annotated: 25
- Modules covered:
  - alignment_engine (4 APIs)
  - impl_scanner (2 APIs)
  - doc_generator (4 APIs)
  - meta_evolve (4 APIs)
  - plugin_system (3 APIs)
  - version_control (3 APIs)
  - cli (3 APIs)
  - meta_validate (2 APIs)

## Validation Results

- Benchmark pass rate: 90.0%
- Ground truth accuracy: 100.0%
