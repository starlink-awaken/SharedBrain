#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Executable ≡ CLI_Command
# 内涵 ≝ {Command, Arguments, Actions}
# 外延 ≝ {e | e ∈ bin ∧ executes(e, CLI_Task)}
# 功能 ⊢ {ExecuteCommand, ParseArgs, SystemOperation}
# =============================================================================

"""
Multi-Authority Example

This example demonstrates how to use multiple authorities in a file's YAML frontmatter.
"""

# Example 1: Single Authority (current standard)
EXAMPLE_SINGLE = """---
Type: Domain
Status: Production
Authority: R0-ACT-SYS-ST01-04_membrane_specification.md
Layer: D
Constraint: [!!] ZeroTrust_Enforcement
---
"""

# Example 2: Multiple Authorities (list format)
EXAMPLE_MULTIPLE_LIST = """---
Type: Domain
Status: Production
Authority:
  - R0-ACT-SYS-ST01-04_membrane_specification.md
  - R0-ACT-SYS-AX01-08_membrane_protocol.md
Layer: D
Constraint: [!!] ZeroTrust_Enforcement
---
"""

# Example 3: Multiple Authorities (comma-separated)
EXAMPLE_MULTIPLE_COMMA = """---
Type: Domain
Status: Production
Authority: R0-ACT-SYS-ST01-04_membrane_specification.md, R0-ACT-SYS-AX01-08_membrane_protocol.md
Layer: D
Constraint: [!!] ZeroTrust_Enforcement
---
"""

# Example 4: With explicit priority
EXAMPLE_WITH_PRIORITY = """---
Type: Domain
Status: Production
Authority:
  - primary: R0-ACT-SYS-ST01-04_membrane_specification.md
  - secondary: R0-ACT-SYS-AX01-08_membrane_protocol.md
Layer: D
Constraint: [!!] ZeroTrust_Enforcement
---
"""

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
