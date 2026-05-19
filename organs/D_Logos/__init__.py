from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for __init__.py'
Tags:
- auto-metadata
Authority: organs/D-Logos/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================


"""D-Logos - 逻各斯域

SharedBrain 项目的文档管理器官，负责文档基因组、对齐验证和 Agent 智能索引。

快速开始:
    from D_Logos.organs import AlignmentEngine, RequirementManager

安装:
    pip install -e D-Logos
"""

__version__ = "2.1.0"
