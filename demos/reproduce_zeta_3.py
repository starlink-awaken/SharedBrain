#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Reproduce Zeta 3 ≡ Module
# 内涵 ≝ {Reproduce, Zeta, 3}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, ReproduceZeta3)}
# 功能 ⊢ {Reproduce_Zeta, Zeta_3, 3_Init}
# =============================================================================

"""
SharedBrain B-OS: Proof of Life & Zeta+3 Reproduction Script.
Run this script to empirically verify all core system capabilities.
"""

import asyncio
import sys
from pathlib import Path

# Setup PYTHONPATH
sys.path.insert(0, str(Path(__file__).parent.parent))

from demos.scenarios.scenario_a_evolution import run_scenario_a
from demos.scenarios.scenario_b_swarm import run_scenario_b
from demos.scenarios.scenario_c_tui import run_scenario_c


class TerminalColors:
    HEADER = '\033[95m'
    OKGREEN = '\033[92m'
    OKCYAN = '\033[96m'
    END = '\033[0m'
    BOLD = '\033[1m'

async def main():
    print(f"""{TerminalColors.OKCYAN}
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║   🧠 B-OS ZETA+3: PROOF OF LIFE REPRODUCTION SUITE           ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝{TerminalColors.END}""")

    print(f"\n{TerminalColors.BOLD}Starting Full System Verification...{TerminalColors.END}")

    # Run Scenarios
    results = []

    # A
    res_a = await run_scenario_a()
    results.append(("Scenario A: Evolution Loop", res_a))

    # B
    res_b = await run_scenario_b()
    results.append(("Scenario B: Swarm Synergy", res_b))

    # C
    res_c = await run_scenario_c()
    results.append(("Scenario C: TUI Command Center", res_c))

    # Summary
    print(f"\n{TerminalColors.HEADER}{'='*60}{TerminalColors.END}")
    print(f"{TerminalColors.HEADER} FINAL VERIFICATION SUMMARY{TerminalColors.END}")
    print(f"{TerminalColors.HEADER}{'='*60}{TerminalColors.END}\n")

    all_passed = True
    for name, success in results:
        status = f"{TerminalColors.OKGREEN}PASS{TerminalColors.END}" if success else f"{TerminalColors.FAIL}FAIL{TerminalColors.END}"
        print(f"  - {name:35} : {status}")
        if not success:
            all_passed = False

    if all_passed:
        print(f"\n{TerminalColors.OKGREEN}🎉 ALL SYSTEMS GO. B-OS is functional and verified.{TerminalColors.END}")
        print(f"📄 Value Report: {TerminalColors.BOLD}docs/reports/value_proposition_zeta_3.md{TerminalColors.END}")
    else:
        print(f"\n{TerminalColors.FAIL}⚠️ Some verification scenarios failed. Check logs above.{TerminalColors.END}")
        sys.exit(1)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nAborted.")
