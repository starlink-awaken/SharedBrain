# SharedBrain Makefile
# Quick commands for common tasks

.PHONY: help install test lint check clean build graph health audit-proposals

help:
	@echo "SharedBrain - Available Commands:"
	@echo ""
	@echo "  make install    Install dependencies"
	@echo "  make test       Run tests"
	@echo "  make lint       Run code linting"
	@echo "  make check      Run governance checks"
	@echo "  make audit-proposals  Audit RFC/proposal documents for governance violations"
	@echo "  make graph      Build knowledge graph"
	@echo "  make health     Show system health"
	@echo "  make clean      Clean cache files"

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

test:
	pytest tests/ -v

lint:
	ruff check 10-support/01-scripts/

check:
	python 10-support/01-scripts/governance_check.py
	python 10-support/01-scripts/link_check.py

audit-proposals:
	python 10-support/01-scripts/rfc_audit.py --scan-working-area

graph:
	python 10-support/01-scripts/synapse.py build

health:
	python 10-support/01-scripts/synapse.py health

clean:
	rm -rf __pycache__
	rm -rf .pytest_cache
	rm -rf .ruff_cache
	rm -rf *.pyc
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
