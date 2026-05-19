#!/bin/bash
#
# System Monitoring Example
#
# Demonstrates how to monitor system health.

set -e

echo "=========================================="
echo "📊 System Monitoring Example"
echo "=========================================="
echo ""

# Check if we're in project root
if [ ! -f "bin/bos" ]; then
    echo "❌ Error: Please run from project root"
    exit 1
fi

echo "1️⃣  System health check"
echo "   Command: ./bin/bos health"
./bin/bos health 2>/dev/null || echo "   ⚠️  Health check requires running system"
echo ""

echo "2️⃣  System pulse (real-time events)"
echo "   Command: ./bin/bos pulse --limit 10"
timeout 5 ./bin/bos pulse --limit 10 2>/dev/null || echo "   ℹ️  Showing last 10 events (if available)"
echo ""

echo "3️⃣  Check specific organ status"
echo "   Command: ./bin/bos organ list"
./bin/bos organ list 2>/dev/null || echo "   ⚠️  Requires running system"
echo ""

echo "4️⃣  View metrics (if available)"
echo "   Command: ./bin/bos metrics"
./bin/bos metrics 2>/dev/null || echo "   ⚠️  Metrics endpoint not available"
echo ""

echo "5️⃣  Check layer violations"
echo "   Command: python3 bin/validate_layer_isolation.py"
python3 bin/validate_layer_isolation.py | tail -5
echo ""

echo "=========================================="
echo "💡 Monitoring Tips:"
echo "   - Use 'bos pulse --watch' for real-time monitoring"
echo "   - Set up alerts for critical organs"
echo "   - Check logs: tail -f analysis/analysis/logs/bos.log"
echo "=========================================="
