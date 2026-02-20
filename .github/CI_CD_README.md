---
Type: Document
Status: ACTIVE
Version: '1.0'
Owner: '@Worker'
Created: '2026-02-20'
Layer: L4
---
# CI/CD Pipeline Documentation

## Overview

SharedBrain uses GitHub Actions for continuous integration and deployment.

## Pipeline Structure

### CI Pipeline

| Job | Description | Parallel |
|-----|-------------|----------|
| `lint` | Code quality checks (ruff, black, mypy) | Yes |
| `test` | Unit and integration tests | Yes |
| `security` | Vulnerability and security scans | Yes |
| `governance` | Architecture governance checks | No |

### CD Pipeline

| Environment | Trigger | Description |
|-------------|---------|-------------|
| Dev | Push to `develop` branch | Automatic deployment |
| Staging | Manual workflow dispatch | Pre-release testing |
| Prod | Push to `main` branch | Production deployment |

## Running Locally

### Install Dependencies

```bash
# Production dependencies
pip install -r requirements.txt

# Development dependencies
pip install -r requirements-dev.txt
```

### Run Tests

```bash
# All tests
pytest tests/ -v

# Unit tests only
pytest tests/unit/ -v

# With coverage
pytest tests/ --cov=. --cov-report=html
```

### Run Linting

```bash
# Ruff linting
ruff check .

# Black formatting check
black --check .

# Type checking
mypy 08-infrastructure/02-systems/
```

### Deploy Locally

```bash
# Dry run (simulation)
python deploy.py --env=dev --dry-run

# Actual deployment
python deploy.py --env=dev
```

## Environment Configuration

See `deploy-config.yaml` for environment-specific settings.

## Notifications

Configure notifications in GitHub repository settings:
- GitHub Actions status checks on PRs
- Deployment notifications (configure in workflow)

## Troubleshooting

### Tests Failing

1. Check test logs in GitHub Actions
2. Run locally: `pytest tests/ -v --tb=long`
3. Verify all dependencies are installed

### Deployment Issues

1. Check pre-deployment checks passed
2. Verify environment variables are set
3. Check deployment logs in GitHub Actions
