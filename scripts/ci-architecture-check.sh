#!/bin/bash
# =============================================================================
# CI Architecture Compliance Check - Local Runner
# =============================================================================
# 内涵: 本地运行架构合规检查脚本
# 外延: 开发者在提交前验证架构层隔离
# 功能: 运行 validate_layer_isolation.py 并输出格式化结果
# =============================================================================

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
VALIDATOR="${PROJECT_ROOT}/bin/validate_layer_isolation.py"

# Functions
print_header() {
    echo ""
    echo -e "${BLUE}══════════════════════════════════════════════════════════════${NC}"
    echo -e "${BLUE}  Architecture Compliance Check${NC}"
    echo -e "${BLUE}══════════════════════════════════════════════════════════════${NC}"
    echo ""
}

print_usage() {
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  --json       Output results in JSON format"
    echo "  --strict     Exit with error on any violation (CI mode)"
    echo "  --help       Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0                    # Run normal check"
    echo "  $0 --strict           # Run in strict mode (fails on violations)"
    echo "  $0 --json             # Output JSON results"
}

# Parse arguments
JSON_OUTPUT=false
STRICT_MODE=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --json)
            JSON_OUTPUT=true
            shift
            ;;
        --strict)
            STRICT_MODE=true
            shift
            ;;
        --help|-h)
            print_usage
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            print_usage
            exit 1
            ;;
    esac
done

# Main
print_header

# Check if validator exists
if [[ ! -f "$VALIDATOR" ]]; then
    echo -e "${RED}❌ Error: Validator script not found at ${VALIDATOR}${NC}"
    exit 1
fi

echo -e "${BLUE}📋 Running architecture layer isolation check...${NC}"
echo ""

# Build command
CMD="python3 \"${VALIDATOR}\""
if [[ "$JSON_OUTPUT" == true ]]; then
    CMD="${CMD} --json"
fi
if [[ "$STRICT_MODE" == true ]]; then
    CMD="${CMD} --strict"
fi

# Run the check
if [[ "$JSON_OUTPUT" == true ]]; then
    eval "$CMD"
else
    # Run and capture exit code, but show output
    set +e
    eval "$CMD"
    EXIT_CODE=$?
    set -e
    
    echo ""
    if [[ $EXIT_CODE -eq 0 ]]; then
        echo -e "${GREEN}✅ Architecture compliance check passed!${NC}"
    else
        echo -e "${RED}❌ Architecture compliance check failed!${NC}"
        if [[ "$STRICT_MODE" == false ]]; then
            echo ""
            echo -e "${YELLOW}💡 Tip: Run with --strict to fail on violations (CI mode)${NC}"
        fi
    fi
    
    exit $EXIT_CODE
fi
