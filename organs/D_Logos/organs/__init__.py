from __future__ import annotations

"""
---
Type: Package
Status: Active
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Summary: 'D-Logos organs package — doc-code alignment pipeline and meta-validation'
Authority: organs/D-Logos/AGENTS.md
Tags:
- logos
- alignment
- pipeline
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
from .alignment_engine import (
    AlignmentCategory,
    AlignmentEngine,
    AlignmentIssue,
    AlignmentSeverity,
    EnhancedDiffReport,
    ScanResult,
)
from .config_manager import (
    AuthorityGraphConfig,
    AutoFixConfig,
    BenchmarkConfig,
    GovernanceConfig,
    MetaValidateConfig,
    QualityConfig,
    get_config,
)
from .diff_analyzer import DiffAnalyzer, DiffReport, DiffType, MatchConfidence, MatchResult
from .doc_extractor import (
    Declaration,
    DeclarationStatus,
    DeclarationType,
    DocStatementExtractor,
    DocumentAST,
)
from .doc_generator import (
    DocGenerator,
    ParsedEntity,
    ParsedModule,
    generate_doc,
)
from .document import (
    DocumentFactory,
    DocumentMetadata,
    DocumentType,
    IDocument,
    MarkdownDocument,
    PythonDocument,
    Reference,
    open_document,
)
from .impl_scanner import CodeEntity, ImplementationManifest, ImplementationScanner
from .meta_evolve import (
    ChangeSemantics,
    ChangeSemanticsAnalyzer,
    ChangeType,
    CodeChange,
    DocumentUpdate,
    ImpactLevel,
    ImpactPrediction,
    MetaEvolveEngine,
    UpdatePattern,
    UpdatePatternLearner,
    UpdateResult,
    UpdateSuggestion,
    UpdateSuggestionGenerator,
    UpdateType,
)
from .meta_validate import (
    BenchmarkResult,
    ConfidenceScore,
    GroundTruth,
    MetaValidateEngine,
    MetaValidationReport,
    ValidationResult,
    ValidationStatus,
    ValidationVerification,
)
from .meta_validate_types import FalseNegative, FalsePositive
from .pipeline import (
    AlignStep,
    BatchAlignStep,
    BatchEvolveStep,
    BatchItem,
    BatchResult,
    BatchScanStep,
    BatchValidateStep,
    EvolveStep,
    Pipeline,
    PipelineState,
    PipelineStatus,
    PipelineStep,
    ProgressInfo,
    ScanStep,
    StepResult,
    StepStatus,
    ValidateStep,
    create_full_pipeline,
    create_scan_pipeline,
    process_batch,
)
from .plugin_system import (
    DocPlugin,
    JsonProcessor,
    MarkdownProcessor,
    PluginManager,
    PluginMetadata,
    PluginPipeline,
    PluginRegistry,
    ReStructuredTextProcessor,
    YamlProcessor,
    get_plugin_manager,
    process_content,
    process_document,
)
from .req_manager import (
    Requirement,
    RequirementManager,
    RequirementStatus,
    RequirementType,
    TraceabilityMatrix,
)
from .version_control import ChangeSummary, GitVC, VersionCommit

__all__ = [
    # Pipeline
    "Pipeline",
    "PipelineState",
    "PipelineStatus",
    "PipelineStep",
    "ScanStep",
    "AlignStep",
    "ValidateStep",
    "EvolveStep",
    "BatchScanStep",
    "BatchAlignStep",
    "BatchValidateStep",
    "BatchEvolveStep",
    "StepStatus",
    "StepResult",
    "ProgressInfo",
    "BatchItem",
    "BatchResult",
    "create_scan_pipeline",
    "create_full_pipeline",
    "process_batch",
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
    "MetaValidationReport",
    "ValidationResult",
    "ValidationStatus",
    "FalsePositive",
    "FalseNegative",
    "GroundTruth",
    "BenchmarkResult",
    "ValidationVerification",
    "ConfidenceScore",
    # Document abstraction
    "DocumentFactory",
    "DocumentMetadata",
    "DocumentType",
    "IDocument",
    "MarkdownDocument",
    "PythonDocument",
    "Reference",
    "open_document",
    # Governance config
    "GovernanceConfig",
    "get_config",
    "QualityConfig",
    "AutoFixConfig",
    "MetaValidateConfig",
    "AuthorityGraphConfig",
    "BenchmarkConfig",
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
    # Doc Generator
    "DocGenerator",
    "ParsedEntity",
    "ParsedModule",
    "generate_doc",
    # Version Control
    "GitVC",
    "VersionCommit",
    "ChangeSummary",
    # Plugin System
    "DocPlugin",
    "PluginMetadata",
    "PluginRegistry",
    "PluginManager",
    "PluginPipeline",
    "MarkdownProcessor",
    "ReStructuredTextProcessor",
    "YamlProcessor",
    "JsonProcessor",
    "get_plugin_manager",
    "process_document",
    "process_content",
]
