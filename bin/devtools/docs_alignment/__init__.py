from __future__ import annotations

"""
---
Type: Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for __init__.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================


"""文档对齐工具 - O6 战役

提供文档 - 实现对齐自动化能力:
- doc_extractor: 文档声明提取器
- impl_scanner: 代码实现扫描器
- diff_analyzer: 差异分析器
- cli: 命令行工具

Usage:
    from docs.tools import DocStatementExtractor, ImplementationScanner, DiffAnalyzer

    # 扫描文档
    extractor = DocStatementExtractor()
    extractor.extract_from_directory(Path("docs"))

    # 扫描代码
    scanner = ImplementationScanner(Path("."))
    manifest = scanner.scan()

    # 分析差异
    analyzer = DiffAnalyzer()
    report = analyzer.analyze(doc_ast_path, impl_manifest_path)
"""

from .diff_analyzer import DiffAnalyzer, DiffReport, DiffType, MatchConfidence, MatchResult
from .doc_extractor import (
    Declaration,
    DeclarationStatus,
    DeclarationType,
    DocStatementExtractor,
    DocumentAST,
)
from .impl_scanner import CodeEntity, ImplementationManifest, ImplementationScanner

__all__ = [
    # Doc Extractor
    "DocStatementExtractor",
    "Declaration",
    "DeclarationType",
    "DeclarationStatus",
    "DocumentAST",
    # Implementation Scanner
    "ImplementationScanner",
    "CodeEntity",
    "ImplementationManifest",
    # Diff Analyzer
    "DiffAnalyzer",
    "DiffType",
    "MatchConfidence",
    "MatchResult",
    "DiffReport",
]
