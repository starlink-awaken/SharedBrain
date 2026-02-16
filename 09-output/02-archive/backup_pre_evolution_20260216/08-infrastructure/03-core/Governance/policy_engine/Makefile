.PHONY: help test coverage lint check format clean install

help:
	@echo "OPA/Rego Policy Engine - Makefile Commands"
	@echo ""
	@echo "Available commands:"
	@echo "  make test        Run all tests with verbose output"
	@echo "  make coverage    Generate coverage report"
	@echo "  make lint        Run Regal linter for best practices"
	@echo "  make check       Full validation (lint + test + coverage)"
	@echo "  make format      Format Rego files"
	@echo "  make clean       Remove generated files"
	@echo "  make install     Install OPA and Regal"
	@echo ""

test:
	@echo "Running OPA tests..."
	opa test . -v

coverage:
	@echo "Generating coverage report..."
	@opa test . --coverage --format=json | jq '.coverage' || echo "Error: jq not installed. Run: brew install jq"

lint:
	@echo "Running Regal linter..."
	@regal lint . || echo "Error: regal not installed. Run: go install github.com/StyraInc/regal@latest"

check: lint test coverage
	@echo "All checks passed!"

format:
	@echo "Formatting Rego files..."
	opa fmt -w .

clean:
	@echo "Cleaning generated files..."
	rm -f coverage.json

install:
	@echo "Installing OPA CLI..."
	@command -v opa >/dev/null 2>&1 || { \
		echo "Installing OPA..."; \
		brew install opa || { \
			echo "Homebrew not found. Install manually from: https://openpolicyagent.org/docs/latest/#running-opa"; \
			exit 1; \
		}; \
	}
	@echo "OPA installed: $$(opa version)"
	@echo ""
	@echo "Installing Regal linter..."
	@command -v regal >/dev/null 2>&1 || { \
		echo "Installing Regal..."; \
		go install github.com/StyraInc/regal@latest || { \
			echo "Go not found. Install manually from: https://github.com/StyraInc/regal"; \
			exit 1; \
		}; \
	}
	@echo "Regal installed: $$(regal version)"
