---
Type: Law
Status: ACTIVE
Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md
Layer: L2
Constraint: "[!]"
Membrane:
  Protocol: Standard_Contract_v1
  Interfaces:
  - name: lint
    hook: Z-Spore/engine/primordial_toolkit.py
    desc: 根据此标准执行格式化或规范检查。
  Constraints:
  - trigger: POST_WRITE
    action: audit_compliance
    desc: 产出物必须 100% 符合此标准细则。
Class: Gene
Created: '2026-03-02'
Updated: '2026-03-02'
Version: 1.0.0
Upstream: Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md
Summary: B-OS 环境配置指南，说明如何配置必需和可选的环境变量
Tags:
- environment
- setup
- configuration
---

# B-OS Environment Setup Guide

This guide explains how to configure the environment for SharedBrain B-OS after the architecture repairs.

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
Environment_Configuration(System) :
    Require(BOS_ROOT) ∧ Optional(CC_SWITCH_DB, ANTIGRAVITY_CFG, BOS_AGENT_ID)
    Define(EnvResolver) : EnvironmentVariables → PhysicalPaths
    Define(Config_Validation) : Validate(BOS_Existence) ∧ Validate(Path_Permissions)
□ (Environment_Valid ↔ ∀ var ∈ Required_Env: var.is_set())
Constraint: "[!!]" (BOS_ROOT_Mandatory)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!!]** | **BOS_ROOT 必填**: 必须设置 BOS_ROOT 环境变量，禁止硬编码路径。 | MANDATORY |
| **[!!]** | **路径验证**: 所有路径必须存在且具有适当权限。 | MANDATORY |
| **[!]** | **软编码**: 所有路径解析必须通过 EnvResolver，禁止硬编码。 | MANDATORY |
| **[?]** | **可选配置**: 可选环境变量必须提供合理的默认值。 | OPTIONAL |

## Prerequisites

- Python 3.12 or later
- macOS or Linux (Windows support planned but not yet implemented)

## Required Environment Variables

### BOS_ROOT (Required)

The root directory of your B-OS installation. This is now **required** and no longer has a hardcoded fallback.

```bash
export BOS_ROOT=/path/to/SharedBrain
```

**Why it's required:**
- Eliminates hardcoded paths in the codebase
- Makes B-OS portable across different systems
- Enables proper path resolution for all modules

**Example:**
```bash
# If you're in the SharedBrain directory
export BOS_ROOT=$(pwd)

# Or specify absolute path
export BOS_ROOT=/Users/username/SharedBrain
```

### Optional Environment Variables

#### CC_SWITCH_DB

Path to the cc-switch database file.

```bash
export CC_SWITCH_DB=/path/to/cc-switch.db
```

#### ANTIGRAVITY_CFG

Path to the Antigravity tools accounts configuration.

```bash
export ANTIGRAVITY_CFG=/path/to/.antigravity_tools/accounts.json
```

#### BOS_AGENT_ID

Identifier for the B-OS agent instance.

```bash
export BOS_AGENT_ID=your-agent-id
```

## Configuration Files

### ACT-env.yaml / ACT-env.json

Located at `$BOS_ROOT/Z-Core/`, these files define path aliases and thresholds.

**Example ACT-env.yaml:**
```yaml
PATHS:
  DATA_DIR: "data/storage"
  LOG_DIR: "logs"
  CACHE_DIR: "cache"

THRESHOLD:
  MAX_RETRIES: 5
  TIMEOUT: 30
  MEMORY_LIMIT: 4096
```

**Path Resolution Priority:**
1. Environment variable (highest priority)
2. YAML configuration file (ACT-env.yaml)
3. JSON configuration file (ACT-env.json)

## Permanent Setup

### For Bash

Add to `~/.bashrc` or `~/.bash_profile`:

```bash
export BOS_ROOT=/path/to/SharedBrain
export CC_SWITCH_DB=/path/to/cc-switch.db
export ANTIGRAVITY_CFG=/path/to/.antigravity_tools/accounts.json
export BOS_AGENT_ID=your-agent-id
```

### For Zsh

Add to `~/.zshrc`:

```bash
export BOS_ROOT=/path/to/SharedBrain
export CC_SWITCH_DB=/path/to/cc-switch.db
export ANTIGRAVITY_CFG=/path/to/.antigravity_tools/accounts.json
export BOS_AGENT_ID=your-agent-id
```

### For Fish Shell

Add to `~/.config/fish/config.fish`:

```fish
set -x BOS_ROOT /path/to/SharedBrain
set -x CC_SWITCH_DB /path/to/cc-switch.db
set -x ANTIGRAVITY_CFG /path/to/.antigravity_tools/accounts.json
set -x BOS_AGENT_ID your-agent-id
```

## Verification

After setting up the environment, verify the configuration:

```bash
# Check BOS_ROOT
echo $BOS_ROOT

# Verify the directory exists
ls -la $BOS_ROOT

# Test EnvResolver
python3 -c "from nucleus.Z_Spore.engine.env_resolver import EnvResolver; print('Root:', EnvResolver().get_root())"
```

## Common Issues

### Error: "BOS_ROOT environment variable is required"

**Cause:** BOS_ROOT is not set or is empty.

**Solution:**
```bash
export BOS_ROOT=/path/to/SharedBrain
```

### Error: "ModuleNotFoundError: No module named 'Z_Spore'"

**Cause:** The nucleus/Z-Spore directory structure is not accessible.

**Solution:**
- Ensure you're running from the BOS_ROOT directory
- The symlink `nucleus/Z_Spore -> Z-Spore` should exist
- If missing, create it:
  ```bash
  cd $BOS_ROOT/nucleus
  ln -s Z-Spore Z_Spore
  ```

### Path Resolution Issues

**Cause:** Configuration file not found or incorrect format.

**Solution:**
- Check `$BOS_ROOT/Z-Core/ACT-env.yaml` exists
- Validate YAML syntax
- Ensure PATHS section is properly formatted

## Architecture Changes

### P1.1: Hardcoded Path Removal

All hardcoded paths have been replaced with:
- `EnvResolver` for path resolution
- Environment variable checks
- Configuration file loading

**Benefits:**
- Portable installation
- Clear error messages
- Easier configuration management

### P1.2: Sandbox State Management

Sandbox activation now uses thread-safe `_SandboxManager` class with reference counting.

**No configuration needed** - this is an internal improvement.

### P1.4: Bootstrap Enhancement

The `LinkManager` class now:
- Validates symlinks during creation
- Automatically recovers broken links
- Provides detailed operation summaries

**Usage:**
```python
from nucleus.Z_Spore.bootstrap import LinkManager

manager = LinkManager(workspace, spore_root)
manager.create_or_update_link("source.py", "target/link.py")
manager.print_summary()
```

### P1.5: CognitiveBus API

Improved type hints and documentation for better IDE support and code clarity.

## Next Steps

1. Set up the environment variables as described above
2. Run the unit tests to verify the installation:
   ```bash
   python3 -m pytest tests/unit/microkernel/engine/ -v
   ```
3. Review the bootstrap usage guide for running the system
4. Check the architecture documentation for system design details

## Support

For issues or questions:
1. Check the error messages for missing environment variables
2. Verify file paths and permissions
3. Review the configuration file format
4. Check the unit tests for examples
