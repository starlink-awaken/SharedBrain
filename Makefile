.DEFAULT_GOAL := help
SHELL := /bin/bash
PYTHON ?= $(shell if [ -x .venv/bin/python ]; then echo .venv/bin/python; else echo python3; fi)
RUFF ?= $(shell if [ -x .venv/bin/ruff ]; then echo .venv/bin/ruff; else echo ruff; fi)
PRE_COMMIT ?= $(shell if [ -x .venv/bin/pre-commit ]; then echo .venv/bin/pre-commit; else echo pre-commit; fi)
MKDOCS ?= $(shell if [ -x .venv/bin/mkdocs ]; then echo .venv/bin/mkdocs; else echo mkdocs; fi)

# ============================================================================
# SharedBrain B-OS — Developer Commands
# ============================================================================

.PHONY: help install install-dev test test-unit test-integration lint lint-ci format type-check audit clean docs docker-build docker-up docker-down pulse

help: ## Show this help message
	@echo "SharedBrain B-OS v10.0.0 — Developer Commands"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

# --- Setup ---
install: ## Install core dependencies
	$(PYTHON) -m pip install -r requirements.txt

install-dev: ## Install development dependencies
	$(PYTHON) -m pip install -r requirements-dev.txt
	$(PYTHON) -m pre_commit install

# --- Testing ---
test: test-unit ## Run all tests (alias for test-unit)

test-unit: ## Run unit tests
	$(PYTHON) -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=short

test-integration: ## Run integration tests
	$(PYTHON) -m pytest tests/integration/ -q --timeout=120 --override-ini="addopts=" --tb=short

test-coverage: ## Run tests with coverage report
	$(PYTHON) -m pytest tests/unit/ --cov=bin --cov=nucleus --cov=organs --cov-report=html --cov-report=term-missing --timeout=60 --override-ini="addopts="

# --- Code Quality ---
lint: ## Run ruff linter (advisory)
	$(RUFF) check . --ignore E902

lint-ci: ## Run ruff linter as CI gate (fails on findings in core paths)
	$(RUFF) check bin/ nucleus/ organs/ --select E,W,F,I,B,C4,UP,BLE --ignore E501,E402,E701,F821,F401,F822,E902,B008,UP040,UP046,UP047 --exclude '*/growth/*'

format: ## Format code with ruff
	$(RUFF) format .
	$(RUFF) check --fix . --ignore E902

type-check: ## Run mypy type checking
	$(PYTHON) -m mypy nucleus/interfaces/contracts/ --ignore-missing-imports --follow-imports=skip --no-error-summary --python-version=3.13

# --- Governance ---
audit: ## Run metadata audit
	$(PYTHON) bin/metadata_audit.py --strict

layer-check: ## Validate layer isolation (no reverse imports)
	$(PYTHON) bin/validate_layer_isolation.py

import-check: ## Validate import topology
	$(PYTHON) bin/check_import_topology.py

import-check-organ: ## Validate import topology including organs/**/tests
	$(PYTHON) bin/check_import_topology.py --include-organ-tests

import-check-env: ## Validate module-scope env mutations in test topology
	$(PYTHON) bin/check_import_topology.py --include-organ-tests --check-env-mutations

ci-gates: lint-ci layer-check import-check import-check-organ import-check-env audit ## Run all CI quality gates
	@echo "All CI quality gates passed ✓"

ci-full: ci-gates test-unit ## Full CI pipeline (gates + unit tests)
	@echo "Full CI pipeline passed ✓"

pulse: ## Show system pulse (last 10 events)
	./bin/bos pulse --limit 10

# --- Documentation ---
docs: ## Serve documentation locally (requires mkdocs)
	$(MKDOCS) serve

docs-build: ## Build documentation site
	$(MKDOCS) build

# --- Docker ---
docker-build: ## Build Docker image
	docker build -f deployment/Dockerfile -t sharedbrain:latest .

docker-up: ## Start services with docker-compose
	docker compose up -d

docker-down: ## Stop docker-compose services
	docker compose down

# --- Maintenance ---
clean: ## Remove build artifacts and caches
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf htmlcov/ .coverage dist/ build/ *.egg-info

# --- Pre-commit Checks ---
check: lint type-check audit ## Run all pre-commit checks
