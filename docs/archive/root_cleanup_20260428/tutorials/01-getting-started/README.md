# Getting Started Tutorial

Your first 15 minutes with SharedBrain B-OS.

## Overview

By the end of this tutorial, you will:
- ✅ Install and run B-OS locally
- ✅ Execute your first command
- ✅ Understand basic concepts
- ✅ Know where to find help

**Time:** 15 minutes  
**Level:** Beginner  
**Prerequisites:** Basic command line knowledge

## Prerequisites

Before starting, ensure you have:

- Python ≥ 3.13
- Git
- 2GB free disk space
- Internet connection (for dependencies)

### Check Prerequisites

```bash
# Check Python version
python3 --version  # Should be 3.13 or higher

# Check Git
git --version
```

## Step 1: Clone the Repository (2 min)

```bash
git clone https://github.com/starlink-awaken/SharedBrain.git
cd SharedBrain
```

**Verify:**
```bash
ls
# Should see: bin/, docs/, nucleus/, organs/, README.md, etc.
```

## Step 2: Install Dependencies (3 min)

```bash
# Create virtual environment (recommended)
python3 -m venv .venv

# Activate it
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

**Verify:**
```bash
./bin/bos --version
# Should show: bos version x.x.x
```

## Step 3: Check System Health (2 min)

```bash
# Check CLI is working
./bin/bos --help

# Check system pulse (even if not running)
./bin/bos pulse --limit 5
```

## Step 4: Run Your First Command (2 min)

```bash
# Get system information
./bin/bos status

# Try the assistant
./bin/bos assistant "What is SharedBrain?"
```

## Step 5: Explore Documentation (3 min)

```bash
# Open local docs (if available)
# Or visit: https://starlink-awaken.github.io/SharedBrain

# View README
cat README.md | head -50
```

## Step 6: Run Examples (3 min)

```bash
# Try hello world
cd docs/archive/legacy_20260428/examples/01-hello-world
python3 hello.py

# Try CLI examples
cd ../02-cli-usage
./basic_commands.sh
```

## ✅ Verification Checklist

- [ ] Repository cloned
- [ ] Dependencies installed
- [ ] `./bin/bos --version` works
- [ ] `./bin/bos --help` shows commands
- [ ] Ran hello.py example
- [ ] Read basic documentation

## 🎯 What You Learned

1. **B-OS is a CLI-first system** — Everything starts with `./bin/bos`
2. **Modular architecture** — Different organs handle different tasks
3. **Example-driven** — Check `docs/archive/legacy_20260428/examples/` for patterns
4. **Documentation-rich** — Comprehensive docs in `docs/`

## 🚨 Troubleshooting

### Issue: "command not found: python3"

**Solution:**
```bash
# Use python instead
python --version

# Or install Python 3.13+
# https://python.org/downloads
```

### Issue: "Permission denied: ./bin/bos"

**Solution:**
```bash
chmod +x bin/bos
```

### Issue: "ModuleNotFoundError"

**Solution:**
```bash
# Ensure virtual environment is activated
source .venv/bin/activate
pip install -r requirements.txt
```

## 📚 Next Steps

| Resource | Description |
|----------|-------------|
| [User Guide](../../../../01-users/) | Learn to use B-OS |
| [CLI Guide](../../../../30-user-guides/33-cli-guide.md) | Master the CLI |
| [Developer Tutorial](../02-developer-guide/) | Build your first plugin |
| [Examples](../../../legacy_20260428/examples/) | More code examples |

## 💡 Tips

1. **Use tab completion** — `./bin/bos <TAB>` shows available commands
2. **Check logs** — `tail -f analysis/analysis/logs/bos.log` for debugging
3. **Start small** — Run examples before building your own
4. **Read errors** — Error messages are usually descriptive

## 🎉 Congratulations!

You've successfully set up SharedBrain B-OS and run your first commands!

Ready to dive deeper? Try the [Developer Tutorial](../02-developer-guide/).
