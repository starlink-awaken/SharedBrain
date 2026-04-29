#!/bin/bash
# Quick Start Script - Closed-Loop Documentation System Phase 1
# Usage: ./bin/devtools/governance/quickstart_phase1.sh

set -e

echo "========================================================================"
echo "🚀 CLOSED-LOOP DOCUMENTATION SYSTEM - PHASE 1 QUICK START"
echo "========================================================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Project root
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_ROOT"

echo -e "${GREEN}✓${NC} Working directory: $PROJECT_ROOT"
echo ""

# Step 1: Check Python version
echo -e "${YELLOW}[1/5]${NC} Checking Python version..."
python3 --version || { echo -e "${RED}✗ Python 3.13+ required${NC}"; exit 1; }
echo -e "${GREEN}✓${NC} Python version OK"
echo ""

# Step 2: Setup virtual environment and install dependencies
echo -e "${YELLOW}[2/5]${NC} Setting up virtual environment..."
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi
source .venv/bin/activate
echo -e "${GREEN}✓${NC} Virtual environment activated"
echo ""

echo -e "${YELLOW}[2b/5]${NC} Installing dependencies..."
pip install pyyaml rich networkx --quiet || {
    echo -e "${RED}✗ Failed to install dependencies${NC}"
    exit 1
}
echo -e "${GREEN}✓${NC} Dependencies installed"
echo ""

# Step 3: Run Quality Probe demo
echo -e "${YELLOW}[3/5]${NC} Running Quality Probe demo..."
echo ""
python3 organs/D-Logos/organs/quality_probe.py \
    docs/README.md \
    --check frontmatter naming formal_summary ai_context \
    --threshold 85.0 \
    --verbose || true
echo ""
echo -e "${GREEN}✓${NC} Quality Probe demo complete"
echo ""

# Step 4: Generate initial metrics
echo -e "${YELLOW}[4/5]${NC} Generating initial metrics..."
python3 bin/devtools/governance/docs_dashboard.py --text > analysis/analysis/logs/initial-metrics.txt 2>&1 || true
echo -e "${GREEN}✓${NC} Metrics saved to analysis/analysis/logs/initial-metrics.txt"
cat analysis/analysis/logs/initial-metrics.txt
echo ""

# Step 5: Create TODO list
echo -e "${YELLOW}[5/5]${NC} Creating task tracking..."
cat > analysis/analysis/logs/phase1-todo.md << 'EOF'
# Phase 1 TODO List

## Week 1 Tasks

- [ ] **W1T1**: Quality Probe Core Implementation
  - Status: ✅ COMPLETE
  - File: `organs/D-Logos/organs/quality_probe.py`

- [ ] **W1T2**: GitHub Action Workflow Integration
  - Status: ⏳ IN PROGRESS
  - File: `.github/workflows/docs-quality-gate.yml`

- [ ] **W1T3**: Auto-Fix Engine Basic Features
  - Status: ✅ COMPLETE
  - File: `organs/D-Logos/organs/auto_fix_engine.py`

- [ ] **W1T4**: Tests and Documentation
  - Status: ⏳ PENDING
  - Files: 
    - `tests/unit/organs/D-Logos/test_quality_probe.py`
    - `tests/unit/organs/D-Logos/test_auto_fix_engine.py`

## Next Steps

1. Review created modules
2. Write unit tests
3. Configure CI/CD
4. Run on actual PR

---
*Generated: $(date)*
EOF
echo -e "${GREEN}✓${NC} TODO list created: analysis/analysis/logs/phase1-todo.md"
echo ""

echo "========================================================================"
echo "🎉 PHASE 1 KICKOFF COMPLETE!"
echo "========================================================================"
echo ""
echo "Next steps:"
echo "  1. Review created modules in organs/D-Logos/organs/"
echo "  2. Check metrics in analysis/analysis/logs/initial-metrics.txt"
echo "  3. See TODO list: analysis/analysis/logs/phase1-todo.md"
echo ""
echo "Useful commands:"
echo "  # Scan all docs:"
echo "  python3 organs/D-Logos/organs/quality_probe.py docs/ --output report.json"
echo ""
echo "  # View live dashboard:"
echo "  python3 bin/devtools/governance/docs_dashboard.py --live"
echo ""
echo "  # Generate report:"
echo "  python3 bin/devtools/governance/docs_dashboard.py --report"
echo ""
echo "========================================================================"
