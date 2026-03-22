#!/usr/bin/env python3
"""
---
Type: Domain
Status: Production
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-04_membrane_specification.md
Layer: D
Constraint: [!!] ZeroTrust_Enforcement
---
"""

from __future__ import annotations

if __name__ == "__main__":
    print("Multi-Authority Examples")
    print("=" * 60)
    print("\n1. Single Authority (Current Standard):")
    print(EXAMPLE_SINGLE)

    print("\n2. Multiple Authorities (List Format - Recommended):")
    print(EXAMPLE_MULTIPLE_LIST)

    print("\n3. Multiple Authorities (Comma-Separated):")
    print(EXAMPLE_MULTIPLE_COMMA)

    print("\n4. Multiple Authorities (With Priority):")
    print(EXAMPLE_WITH_PRIORITY)
