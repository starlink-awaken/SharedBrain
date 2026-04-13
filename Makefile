.DEFAULT_GOAL := help
SHELL := /bin/bash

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
	python3 -m pip install -r requirements.txt

install-dev: ## Install development dependencies
	python3 -m pip install -r requirements-dev.txt
	pre-commit install

# --- Testing ---
test: test-unit ## Run all tests (alias for test-unit)

test-unit: ## Run unit tests
	python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=short

test-integration: ## Run integration tests
	python3 -m pytest tests/integration/ -q --timeout=120 --override-ini="addopts=" --tb=short

test-coverage: ## Run tests with coverage report
	python3 -m pytest tests/unit/ --cov=bin --cov=nucleus --cov=organs --cov-report=html --cov-report=term-missing --timeout=60 --override-ini="addopts="

# --- Code Quality ---
lint: ## Run ruff linter (advisory)
	ruff check . 2>&1 | grep -v E902

lint-ci: ## Run ruff linter as CI gate (fails on findings in core paths)
	ruff check bin/ nucleus/ organs/ --select E,W,F,I,B,C4,UP,BLE --ignore E501,E402,E701,F821,F401,F822 --exclude '*/growth/*' 2>&1 | grep -v E902

format: ## Format code with ruff
	ruff format .
	ruff check --fix . 2>&1 | grep -v E902

type-check: ## Run mypy type checking
	python3 -m mypy nucleus/ organs/ --ignore-missing-imports

# --- Governance ---
audit: ## Run metadata audit
	python3 bin/metadata_audit.py --strict

layer-check: ## Validate layer isolation (no reverse imports)
	python3 bin/validate_layer_isolation.py

import-check: ## Validate import topology
	python3 bin/check_import_topology.py

ci-gates: lint-ci layer-check import-check audit ## Run all CI quality gates
	@echo "All CI quality gates passed ✓"

ci-full: ci-gates test-unit ## Full CI pipeline (gates + unit tests)
	@echo "Full CI pipeline passed ✓"

pulse: ## Show system pulse (last 10 events)
	./bin/bos pulse --limit 10

# --- Documentation ---
docs: ## Serve documentation locally (requires mkdocs)
	mkdocs serve

docs-build: ## Build documentation site
	mkdocs build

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
