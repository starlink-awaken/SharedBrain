---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# D_KnowledgeIntegration Development Guide

**Version**: 1.0.0
**Last Updated**: 2026-03-18

---

## 1. Development Environment Setup

### 1.1 Prerequisites

- Python 3.11+
- pip or poetry
- Git

### 1.2 Installation

```bash
# Clone repository
git clone https://github.com/your-org/SharedBrain.git
cd SharedBrain

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -e organs/D_KnowledgeIntegration
pip install -r organs/D_KnowledgeIntegration/requirements-dev.txt
```

### 1.3 Configuration

Create `.env` file:
```bash
# D_KnowledgeIntegration environment variables
FACTGRAPH_PATH=/path/to/factgraph.db
MEMORY_GATEWAY_SECRET=your_secret_key
LOG_LEVEL=DEBUG
```

---

## 2. Project Structure

```
D_KnowledgeIntegration/
├── core/                    # Core interfaces and models
│   ├── __init__.py
│   ├── protocols.py        # Protocol definitions
│   └── models.py          # Data models
├── services/               # Service implementations
│   ├── query/            # KnowledgeQueryService
│   ├── freshness/        # FreshnessManager
│   ├── injection/        # EnhancedContextInjector
│   ├── pattern/          # PatternExtractor
│   ├── optimize/         # BehaviorOptimizer
│   └── adr/             # ADRGenerator
├── api/                  # FastAPI endpoints
├── tests/                # Test suite
│   ├── unit/
│   ├── integration/
│   └── e2e/
└── docs/                # Documentation
```

---

## 3. Development Workflow

### 3.1 Running Tests

```bash
# Run all tests
pytest

# Run unit tests only
pytest tests/unit/ -v

# Run with coverage
pytest --cov=services --cov-report=html

# Run specific test file
pytest tests/unit/test_knowledge_query.py -v
```

### 3.2 Code Style

This project follows:
- **Black** for code formatting
- **Ruff** for linting
- **MyPy** for type checking

```bash
# Format code
black services/ tests/

# Lint code
ruff check services/ tests/

# Type check
mypy services/
```

### 3.3 Pre-commit Hooks

Install pre-commit hooks:
```bash
pre-commit install
```

---

## 4. Implementing a New Service

### 4.1 Create Service Structure

```python
# services/new_service/__init__.py
from .new_service import NewService

__all__ = ["NewService"]
```

```python
# services/new_service/new_service.py
"""New Service Implementation"""
from typing import Protocol

class INewService(Protocol):
    """Service interface"""
    async def do_something(self, param: str) -> str:
        """Do something"""
        ...

class NewService:
    """New service implementation"""

    def __init__(self, dependency: Any):
        self.dependency = dependency

    async def do_something(self, param: str) -> str:
        """Implement the service"""
        result = await self.dependency.process(param)
        return result
```

### 4.2 Write Tests

```python
# tests/unit/test_new_service.py
import pytest
from services.new_service import NewService

class TestNewService:
    @pytest.fixture
    def service(self, test_dependency):
        return NewService(test_dependency)

    @pytest.mark.asyncio
    async def test_do_something(self, service):
        result = await service.do_something("test")
        assert result == "expected"
```

### 4.3 Add API Endpoint

```python
# api/v1/new_service.py
from fastapi import APIRouter
from services.new_service import NewService

router = APIRouter()
service = NewService(dependency)

@router.post("/new-service/action")
async def new_service_action(param: str):
    result = await service.do_something(param)
    return {"result": result}
```

---

## 5. Testing Guidelines

### 5.1 Unit Tests

- Test individual functions/methods
- Use mocks for dependencies
- Aim for 80% coverage
- Keep tests fast (< 100ms)

### 5.2 Integration Tests

- Test component interactions
- Use real dependencies where possible
- Test error handling
- Keep tests reasonably fast (< 1s)

### 5.3 E2E Tests

- Test complete workflows
- Use test databases
- May be slower (< 30s)

### 5.4 Test Fixtures

Use fixtures from `tests/conftest.py`:
- `test_factgraph` - Physics-based test FactGraph (SQLite)
- `test_memory_gateway` - Real MemoryGateway instance for testing
- `test_cognitive_loop` - Full integration test for CognitiveLoop
- `sample_knowledge_item` - Sample knowledge
- `sample_triples` - Sample triples
- `fresh_timestamp` / `stale_timestamp` - Test timestamps

---

## 6. Debugging

### 6.1 Logging

```python
import logging

logger = logging.getLogger(__name__)

async def my_function():
    logger.debug("Entering my_function")
    # ... code ...
    logger.info("Operation completed")
```

### 6.2 Debug Mode

Set environment variable:
```bash
export LOG_LEVEL=DEBUG
```

---

## 7. Common Issues

### 7.1 Import Errors

If you get import errors, make sure:
- All `__init__.py` files exist
- Package is installed in editable mode: `pip install -e .`

### 7.2 Async Issues

If async code doesn't work:
- Make sure to use `async def` for async functions
- Use `await` when calling async functions
- Use `pytest.mark.asyncio` for async tests

### 7.3 Type Errors

Run type checker:
```bash
mypy services/ --ignore-missing-imports
```

---

## 8. Contributing

### 8.1 Code Review Process

1. Create feature branch
2. Write tests
3. Implement feature
4. Run linting and tests
5. Create pull request
6. Get code review
7. Address feedback
8. Merge

### 8.2 Commit Messages

Follow conventional commits:
```
feat: add new feature
fix: fix a bug
docs: update documentation
test: add tests
refactor: refactor code
chore: update dependencies
```

---

## 9. Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Black Code Style](https://black.readthedocs.io/)
- [Ruff Linter](https://ruff.rs/)
