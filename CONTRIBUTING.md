---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
---

# Contributing to SharedBrain (B-OS)

Welcome, Creator. We are thrilled that you want to contribute to the evolution of SharedBrain B-OS. 

Before you write code, you **must** read and understand our digital life constitution: `SOUL.md`. This is not a standard web application; it is a microkernel fractal OS.

## 1. Core Architecture: 7-Chakra Microkernel

B-OS is built on a highly decoupled Microkernel architecture.
* **Z-Core & Z-Microkernel**: The absolute brain and routing hub. Do not modify these unless you are proposing a fundamental paradigm shift.
* **D-Domains (Organs)**: Execution, Economy, Memory, etc. Build your features as standard Organs or Archetypes.
* **BOS-URI**: All internal communication MUST use holographic routing (e.g., `bos://domain/resource/action`). No direct python imports between decoupled domains.

## 2. Strict Boundary: The BaseMembrane

All extensions, sub-systems, and Agent actions must respect the **BaseMembrane**. 
* Do not attempt to bypass BaseMembrane APIs to save time.
* Every physical action must be accounted for in the `EnergyLedger` (EU cost).
* Treat the membrane as a secure wall that only allows explicit, validated data to pass through.

## 3. How to Develop & Test

We use a Daemon-Client architecture for development.

1. **Start the OS Heartbeat (Daemon)**
   In one terminal, boot the system:
   ```bash
   python -m bin.bos_daemon.main
   ```

2. **Send Commands via CLI**
   In another terminal, interact with your running OS:
   ```bash
   ./bin/bos status
   ./bin/bos call bos://execution/...
   ```

3. **Run Tests & Linting**
   Before opening a Pull Request, you must prove your code does not introduce entropy:
   ```bash
   black .
   flake8 .
   pytest
   ```

## 4. The RFC Process (Request for Comments)

If you are proposing a major change to `Z-Core` or adding a new `D-Domain`, please open an Issue using the `Feature Request (Evolution Proposal)` template first. We call these RFCs. They will be reviewed by the Core Council (or @Prime) before implementation begins.