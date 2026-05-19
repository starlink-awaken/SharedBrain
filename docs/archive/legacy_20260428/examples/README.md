# Examples

Practical examples demonstrating how to use SharedBrain B-OS.

## 📁 Directory Structure

| Directory | Description | Files |
|-----------|-------------|-------|
| `01-hello-world/` | Basic usage examples | 3 Python |
| `02-cli-usage/` | CLI command examples | 2 Shell |
| `03-api-integration/` | API integration examples | 1 Python |
| `04-plugin-development/` | Plugin development examples | 1 Python |
| `05-deployment/` | Deployment configurations | Docker, K8s |

## 🚀 Quick Start

### 1. Hello World (Python)

```bash
cd docs/archive/legacy_20260428/examples/01-hello-world
python3 hello.py
```

Output:
```
🤖 SharedBrain B-OS - Hello World Example

1. Initializing state manager...
2. Storing greeting...
3. Retrieving greeting...

✅ Success: Hello, SharedBrain!
```

### 2. CLI Usage

```bash
# Basic commands
./docs/archive/legacy_20260428/examples/02-cli-usage/basic_commands.sh

# System monitoring
./docs/archive/legacy_20260428/examples/02-cli-usage/system_monitoring.sh
```

### 3. API Integration

```bash
cd docs/archive/legacy_20260428/examples/03-api-integration
pip install httpx
python3 http_client.py
```

### 4. Plugin Development

```bash
# Test the example plugin
python3 docs/archive/legacy_20260428/examples/04-plugin-development/my_first_plugin.py
```

### 5. Deployment

```bash
cd docs/archive/legacy_20260428/examples/05-deployment
docker-compose up -d
```

## 📋 Prerequisites

- Python ≥ 3.13
- B-OS cloned: `git clone https://github.com/starlink-awaken/SharedBrain.git`
- Dependencies: `pip install -r requirements.txt`

## 🎯 Example Categories

### 🟢 Beginner
- `01-hello-world/` - Start here!
- `02-cli-usage/basic_commands.sh`

### 🟡 Intermediate
- `03-api-integration/`
- `04-plugin-development/`
- `02-cli-usage/system_monitoring.sh`

### 🔴 Advanced
- `05-deployment/` - Production setups
- `04-plugin-development/` - Full organ implementation

## 🤝 Contributing

Have a useful example? [Submit a PR!](../../../../CONTRIBUTING.md)

### Example Guidelines
- Include clear comments
- Add README with usage instructions
- Test before submitting
- Follow existing patterns

## 📚 Related Documentation

- [User Guide](../../../01-users/)
- [Developer Guide](../../../02-developers/)
- [API Reference](../../../02-developers/03-api/)
