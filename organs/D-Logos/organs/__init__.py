"""D-Logos - 逻各斯域

文档管理器官，负责文档基因组、对齐验证和 Agent 智能索引。

提供三大核心能力:
- 文档基因组管理（Documentation-as-Genome）
- 文档-代码对齐验证
- Agent 智能索引提供

Phase 2 增强能力:
- Meta-Validate: 元验证（验证验证工具）
- Meta-Evolve: 元演化（智能文档更新）

Usage:
    from organs.D_Logos.organs import (
        # 对齐引擎
        AlignmentEngine,
        # 需求管理
        RequirementManager,
        Requirement,
        RequirementStatus,
        RequirementType,
        # 元验证
        MetaValidateEngine,
        # 元演化
        MetaEvolveEngine,
        # 原有工具链
        DocStatementExtractor,
        ImplementationScanner,
        DiffAnalyzer,
    )

    # 使用对齐引擎
    engine = AlignmentEngine()
    engine.scan(docs_dir="docs", code_dir=".")
    report = engine.analyze()
    print(f"对齐率: {report.alignment_rate}%")

    # 使用需求管理
    manager = RequirementManager(Path("."))
    req = manager.create_requirement(
        title="新功能",
        req_type=RequirementType.FUNCTIONAL,
        description="功能描述"
    )

    # 使用元验证
    meta_validate = MetaValidateEngine()
    verification = meta_validate.verify_alignment_result(report)

    # 使用元演化
    meta_evolve = MetaEvolveEngine()
    semantics = meta_evolve.analyze_code_changes(old_code, new_code)
"""

from .alignment_engine import (
    AlignmentEngine,
    AlignmentIssue,
    AlignmentCategory,
    AlignmentSeverity,
    EnhancedDiffReport,
    ScanResult,
)
from .req_manager import (
    RequirementManager,
    Requirement,
    RequirementStatus,
    RequirementType,
    TraceabilityMatrix,
)
from .meta_validate import (
    MetaValidateEngine,
    ValidationStatus,
    FalsePositive,
    FalseNegative,
    GroundTruth,
    BenchmarkResult,
    ValidationVerification,
    ConfidenceScore,
)
from .meta_evolve import (
    MetaEvolveEngine,
    ChangeSemanticsAnalyzer,
    UpdateSuggestionGenerator,
    UpdatePatternLearner,
    ChangeType,
    ImpactLevel,
    UpdateType,
    ChangeSemantics,
    UpdateSuggestion,
    UpdatePattern,
    ImpactPrediction,
    UpdateResult,
    CodeChange,
    DocumentUpdate,
)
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
    # Alignment Engine
    "AlignmentEngine",
    "AlignmentIssue",
    "AlignmentCategory",
    "AlignmentSeverity",
    "EnhancedDiffReport",
    "ScanResult",
    # Requirement Manager
    "RequirementManager",
    "Requirement",
    "RequirementStatus",
    "RequirementType",
    "TraceabilityMatrix",
    # Meta-Validate
    "MetaValidateEngine",
    "ValidationStatus",
    "FalsePositive",
    "FalseNegative",
    "GroundTruth",
    "BenchmarkResult",
    "ValidationVerification",
    "ConfidenceScore",
    # Meta-Evolve
    "MetaEvolveEngine",
    "ChangeSemanticsAnalyzer",
    "UpdateSuggestionGenerator",
    "UpdatePatternLearner",
    "ChangeType",
    "ImpactLevel",
    "UpdateType",
    "ChangeSemantics",
    "UpdateSuggestion",
    "UpdatePattern",
    "ImpactPrediction",
    "UpdateResult",
    "CodeChange",
    "DocumentUpdate",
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
