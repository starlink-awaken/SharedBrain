#!/bin/bash
#
# ---
# Type: Script
# Layer: L3
# Domain: Benchmark
# Status: ACTIVE
# Version: 1.0.0
# Summary: Run performance benchmarks for Facade/Gateway patterns
# ---
#
# Usage:
#   ./scripts/run_benchmarks.sh              # Run all benchmarks
#   ./scripts/run_benchmarks.sh facade       # Run only facade benchmarks
#   ./scripts/run_benchmarks.sh gateway      # Run only gateway benchmarks
#   ./scripts/run_benchmarks.sh verbose      # Run with verbose output
#

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Project root
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  B-OS Facade/Gateway Performance Benchmarks${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Check if pytest is available
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: python3 not found${NC}"
    exit 1
fi

# Install pytest-benchmark if needed
echo -e "${YELLOW}Checking dependencies...${NC}"
python3 -c "import pytest_benchmark" 2>/dev/null || {
    echo -e "${YELLOW}Installing pytest-benchmark...${NC}"
    pip install pytest-benchmark -q
}

# Parse arguments
RUN_MODE="${1:-all}"
VERBOSE=""

if [[ "$RUN_MODE" == "verbose" ]]; then
    VERBOSE="-v"
    RUN_MODE="all"
fi

if [[ "$2" == "verbose" ]]; then
    VERBOSE="-v"
fi

# Function to run benchmarks
run_benchmark() {
    local test_file="$1"
    local test_name="$2"
    
    echo -e "${BLUE}----------------------------------------${NC}"
    echo -e "${BLUE}Running: ${test_name}${NC}"
    echo -e "${BLUE}----------------------------------------${NC}"
    
    if python3 -m pytest "$test_file" -v --tb=short $VERBOSE 2>&1; then
        echo -e "${GREEN}✓ ${test_name} passed${NC}"
        return 0
    else
        echo -e "${RED}✗ ${test_name} failed${NC}"
        return 1
    fi
}

# Track results
FAILED=0

# Run benchmarks based on mode
case "$RUN_MODE" in
    facade|f)
        echo -e "${YELLOW}Running Facade benchmarks only...${NC}"
        run_benchmark "tests/benchmark/test_facade_performance.py" "Facade Performance Tests" || FAILED=$((FAILED + 1))
        ;;
    gateway|g)
        echo -e "${YELLOW}Running Gateway benchmarks only...${NC}"
        run_benchmark "tests/benchmark/test_gateway_performance.py" "Gateway Performance Tests" || FAILED=$((FAILED + 1))
        ;;
    all|*)
        echo -e "${YELLOW}Running all benchmarks...${NC}"
        run_benchmark "tests/benchmark/test_facade_performance.py" "Facade Performance Tests" || FAILED=$((FAILED + 1))
        echo ""
        run_benchmark "tests/benchmark/test_gateway_performance.py" "Gateway Performance Tests" || FAILED=$((FAILED + 1))
        ;;
esac

echo ""
echo -e "${BLUE}========================================${NC}"

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}All benchmarks passed!${NC}"
    echo -e "${BLUE}========================================${NC}"
    
    # Performance requirements summary
    echo ""
    echo -e "${YELLOW}Performance Requirements:${NC}"
    echo "  • Facade overhead < 5%"
    echo "  • Gateway overhead < 10%"
    echo "  • Singleton access < 1μs"
    echo "  • Component access < 100μs"
    echo "  • Cache hit rate > 95%"
    echo ""
    echo -e "${GREEN}✓ All performance requirements met${NC}"
    
    exit 0
else
    echo -e "${RED}Some benchmarks failed!${NC}"
    echo -e "${BLUE}========================================${NC}"
    exit 1
fi
