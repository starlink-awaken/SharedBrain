#!/bin/bash
#
# Basic CLI Commands Example
#
# Demonstrates fundamental bos CLI usage.

set -e  # Exit on error

echo "=========================================="
echo "🔧 Basic CLI Commands Example"
echo "=========================================="
echo ""

# Check if we're in project root
if [ ! -f "bin/bos" ]; then
    echo "❌ Error: Please run from project root"
    echo "   cd /path/to/SharedBrain"
    exit 1
fi

echo "1️⃣  Check CLI version"
echo "   Command: ./bin/bos --version"
./bin/bos --version
echo ""

echo "2️⃣  Show help"
echo "   Command: ./bin/bos --help"
./bin/bos --help | head -20
echo ""

echo "3️⃣  Check system status"
echo "   Command: ./bin/bos status"
./bin/bos status || echo "   ⚠️  System may not be running"
echo ""

echo "4️⃣  View system pulse (last 5 events)"
echo "   Command: ./bin/bos pulse --limit 5"
./bin/bos pulse --limit 5 || echo "   ⚠️  System may not be running"
echo ""

echo "5️⃣  List available commands"
echo "   Command: ./bin/bos --help | grep -E '^  [a-z]'"
./bin/bos --help | grep -E '^  [a-z]' | head -15
echo ""

echo "=========================================="
echo "✅ Basic commands example completed!"
echo "=========================================="
