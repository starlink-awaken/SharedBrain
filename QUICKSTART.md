# SharedBrain B-OS — Quick Start

## Prerequisites
- Python ≥ 3.13
- macOS / Linux

## 1. Install
```bash
git clone https://github.com/starlink-awaken/SharedBrain.git
cd SharedBrain
pip install -r requirements.txt
```

## 2. Initialize
```bash
bin/bos init
```

## 3. System Diagnostics
```bash
bin/bos doctor
```

## 4. Run Demos
```bash
python3 demos/run_all_demos.py    # 14 categories, ~12s
```

## 5. Start Daemon (Optional)
```bash
bin/bos daemon start              # API on :7420, Health on :8080
```

## 6. CLI Usage
```bash
bin/bos --help                    # 43 subcommands
bin/bos pulse --limit 10          # Real-time URI monitor
bin/bos economy balance           # Check EU balance
bin/bos memory stats              # Memory tier statistics
```

## Next Steps
- [Architecture Guide](docs/20-architecture/21-b-os-architecture.md)
- [CLI Reference](docs/30-user-guides/33-cli-guide.md)
- [API Documentation](docs/60-api/)
- [Full Documentation](docs/)
