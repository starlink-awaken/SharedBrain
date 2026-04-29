# B-OS Quick Start Guide

## 🚀 Environment Setup

### 1. Prerequisites
- Python 3.10+
- SQLite 3.38+
- Git

### 2. Installation
```bash
# Clone the repository
git clone https://github.com/starlink-awaken/SharedBrain.git
cd SharedBrain

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies (including dev tools)
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### 3. Verification
Run the core architecture and consistency tests:
```bash
# Verify import topology and layer isolation
python3 bin/check_import_topology.py

# Run unit tests
pytest tests/unit/nucleus
```

## 🧠 Basic Usage

### Initialize the Node
```bash
bos init
```

### Start the Daemon
```bash
bos daemon start
```

### Submit a Vision
```bash
bos vision submit "Identify top 3 longevity researchers in 2026"
```

### View Live Dashboard
```bash
bos dashboard
```

## 📜 Developer Commands
- **Lint**: `make lint`
- **Format**: `make format`
- **Audit**: `make audit`
- **Full Test**: `make test`
