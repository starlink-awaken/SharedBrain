---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
---

# Contributing to SharedBrain (B-OS)

Welcome, Creator. We are thrilled that you want to contribute to the evolution of SharedBrain B-OS.

Before you write code, you **must** read and understand our digital life constitution: `SOUL.md`. This is not a standard web application; it is a microkernel fractal OS.

## 1. Core Architecture: Z-Spore Microkernel

B-OS is built on a highly decoupled Microkernel architecture (Z-Spore).
* **Z-Core & Z-Microkernel**: The absolute brain and routing hub. Do not modify these unless you are proposing a fundamental paradigm shift.
* **D-Domains (Organs)**: Execution, Economy, Memory, etc. Build your features as standard Organs or Archetypes.
* **BOS-URI**: All internal communication MUST use holographic routing (e.g., `bos://domain/resource/action`). No direct python imports between decoupled domains.

## 2. The Iron Laws of Governance (必须遵守)

We enforce strict governance to maintain the purity of the architecture.

### 2.1 根目录洁癖 (Root Directory Sanctity)
**DO NOT** create new directories in the root.
- ✅ `nucleus/`, `bin/`, `docs/`, `tests/`
- ❌ `scripts/`, `configs/`, `my-feature/`

### 2.2 命名规范 (Naming Convention)
All documentation and directories must use **kebab-case** (lowercase with hyphens).
- ✅ `docs/my-feature-design.md`
- ❌ `docs/MyFeatureDesign.md`

See [docs/50-reference/standards/01-naming-convention.md](docs/50-reference/standards/01-naming-convention.md) for full details.

### 2.3 结构检查 (Structure Check)
Before submitting, run the structure scanner:
```bash
python3 bin/devtools/governance/scanners/structure_scanner.py
```
If it fails, your PR will be rejected.

## 3. How to Develop & Test

We use a Daemon-Client architecture for development.

1. **Start the OS Heartbeat (Daemon)**
   In one terminal, boot the system:
   ```bash
   python3 bin/bos_daemon/main.py
   ```

2. **Send Commands via CLI**
   In another terminal, interact with your running OS:
   ```bash
   python3 bin/ops/bos_shell.py status
   ```

3. **Run Tests & Linting**
   We use `ruff` for linting and formatting.
   ```bash
   pip install -r requirements-dev.txt
   pre-commit run --all-files
   pytest
   ```

## 4. Documentation
Documentation is code.
- Keep `docs/` structure clean and flat.
- Use `kebab-case` for all filenames.
- Ensure all Z-Core docs have valid YAML metadata.

Thank you for respecting the sanctity of the SharedBrain.
