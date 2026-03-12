"""
---
Type: Organ
Status: Active
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Summary: 'D-Logos Pipeline step implementations - scan, align, validate, evolve'
Authority: organs/D-Logos/AGENTS.md
Tags:
- pipeline
- steps
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Pipeline Steps ≡ Pipeline
# 内涵 ≝ {Pipeline, Steps}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, PipelineSteps)}
# 功能 ⊢ {Pipeline_Steps, Init_Pipeline, Validate_Steps}
# =============================================================================
import time
from abc import ABC, abstractmethod
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from .alignment_engine import AlignmentEngine
from .meta_evolve import MetaEvolveEngine
from .meta_validate import MetaValidateEngine
from .pipeline_models import (
    BatchItem,
    BatchResult,
    ProgressInfo,
    StepResult,
    StepStatus,
)

# ============================================================
# Pipeline 步骤基类
# ============================================================


class PipelineStep(ABC, BaseMembrane):
    """Pipeline 步骤基类"""

    def __init__(self, name: str):
        super().__init__()
        self.name = name
        self._result: StepResult | None = None
        self._progress_callback: Callable[[ProgressInfo], None] | None = None

    @abstractmethod
    def execute(self, context: dict, progress: ProgressInfo) -> StepResult:
        """执行步骤"""
        pass

    def set_progress_callback(self, callback: Callable[[ProgressInfo], None]):
        """设置进度回调"""
        self._progress_callback = callback

    def _update_progress(self, progress: ProgressInfo):
        """更新进度"""
        if self._progress_callback:
            self._progress_callback(progress)

    @property
    def result(self) -> StepResult | None:
        return self._result


class ScanStep(PipelineStep, BaseMembrane):
    """扫描步骤 - 扫描文档和代码"""

    def __init__(
        self,
        docs_dir: Path | None = None,
        code_dir: Path | None = None,
        parallel: bool = True,
        max_workers: int = 4,
    ):
        super().__init__("scan")
        self.docs_dir = docs_dir
        self.code_dir = code_dir
        self.parallel = parallel
        self.max_workers = max_workers

    def execute(self, context: dict, progress: ProgressInfo) -> StepResult:
        start_time = time.time()
        result = StepResult(
            step_name=self.name,
            status=StepStatus.RUNNING,
            start_time=start_time,
        )

        try:
            # 创建 AlignmentEngine
            root = context.get("root", Path("."))
            engine = AlignmentEngine(root)

            # 执行扫描
            scan_result = engine.scan(
                docs_dir=self.docs_dir,
                code_dir=self.code_dir,
            )

            # 更新上下文
            context["scan_result"] = scan_result
            context["doc_ast_path"] = scan_result.doc_ast_path
            context["impl_manifest_path"] = scan_result.impl_manifest_path

            result.status = StepStatus.COMPLETED
            result.output = {
                "doc_count": scan_result.doc_count,
                "code_entity_count": scan_result.code_entity_count,
                "doc_ast_path": str(scan_result.doc_ast_path),
                "impl_manifest_path": str(scan_result.impl_manifest_path),
            }
            result.items_processed = scan_result.doc_count + scan_result.code_entity_count
            progress.completed = result.items_processed

        except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
            result.status = StepStatus.FAILED
            result.error = str(e)
            progress.failed += 1

        result.end_time = time.time()
        result.duration = result.end_time - result.start_time
        self._result = result
        return result


class BatchScanStep(PipelineStep, BaseMembrane):
    """批量扫描步骤 - 支持并行扫描多个文档/代码目录"""

    def __init__(
        self,
        items: list[BatchItem],
        parallel: bool = True,
        max_workers: int = 4,
        isolate_failures: bool = True,
    ):
        super().__init__("batch_scan")
        self.items = items
        self.parallel = parallel
        self.max_workers = max_workers
        self.isolate_failures = isolate_failures

    def execute(self, context: dict, progress: ProgressInfo) -> StepResult:
        start_time = time.time()
        result = StepResult(
            step_name=self.name,
            status=StepStatus.RUNNING,
            start_time=start_time,
        )

        progress.total = len(self.items)
        results = []

        try:
            if self.parallel:
                results = self._execute_parallel()
            else:
                results = self._execute_sequential()

            # 统计结果
            completed = sum(1 for r in results if r.status == StepStatus.COMPLETED)
            failed = sum(1 for r in results if r.status == StepStatus.FAILED)

            result.items_processed = completed
            result.items_failed = failed
            result.status = StepStatus.COMPLETED if failed == 0 else StepStatus.COMPLETED
            result.output = BatchResult(
                total=len(self.items),
                completed=completed,
                failed=failed,
                skipped=0,
                results=results,
                duration=time.time() - start_time,
            )

            context["batch_results"] = results

        except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
            result.status = StepStatus.FAILED
            result.error = str(e)

        result.end_time = time.time()
        result.duration = result.end_time - result.start_time
        self._result = result
        return result

    def _execute_parallel(self) -> list[BatchItem]:
        """并行执行扫描"""
        results = []

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_item = {executor.submit(self._scan_single, item): item for item in self.items}

            for future in as_completed(future_to_item):
                item = future_to_item[future]
                try:
                    scanned_item = future.result()
                    results.append(scanned_item)
                except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
                    if self.isolate_failures:
                        item.status = StepStatus.FAILED
                        item.error = str(e)
                        results.append(item)
                    else:
                        raise

        return results

    def _execute_sequential(self) -> list[BatchItem]:
        """顺序执行扫描"""
        results = []
        for item in self.items:
            try:
                scanned_item = self._scan_single(item)
                results.append(scanned_item)
            except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
                if self.isolate_failures:
                    item.status = StepStatus.FAILED
                    item.error = str(e)
                    results.append(item)
                else:
                    raise
        return results

    def _scan_single(self, item: BatchItem) -> BatchItem:
        """扫描单个项目"""
        item.status = StepStatus.RUNNING

        # 使用 AlignmentEngine 扫描
        root = item.metadata.get("root", Path("."))
        engine = AlignmentEngine(root)

        # 根据路径类型决定扫描方式
        if item.path.is_dir():
            # 扫描目录
            doc_path = item.doc_path or item.path / "docs"
            code_path = item.code_path or item.path

            if doc_path.exists():
                scan_result = engine.scan(docs_dir=doc_path, code_dir=code_path)
                item.result = scan_result
            else:
                scan_result = engine.scan(code_dir=code_path, skip_docs=True)
                item.result = scan_result
        else:
            # 扫描单个文件
            item.result = {"file": str(item.path)}

        item.status = StepStatus.COMPLETED
        return item


class AlignStep(PipelineStep, BaseMembrane):
    """对齐步骤 - 分析文档-代码差异"""

    def __init__(self):
        super().__init__("align")

    def execute(self, context: dict, progress: ProgressInfo) -> StepResult:
        start_time = time.time()
        result = StepResult(
            step_name=self.name,
            status=StepStatus.RUNNING,
            start_time=start_time,
        )

        try:
            doc_ast_path = context.get("doc_ast_path")
            impl_manifest_path = context.get("impl_manifest_path")

            if not doc_ast_path or not impl_manifest_path:
                raise ValueError("缺少扫描结果，请先执行 ScanStep")

            # 创建 AlignmentEngine
            root = context.get("root", Path("."))
            engine = AlignmentEngine(root)

            # 执行对齐分析
            report = engine.analyze(
                doc_ast_path=doc_ast_path,
                impl_manifest_path=impl_manifest_path,
            )

            # 更新上下文
            context["alignment_report"] = report

            result.status = StepStatus.COMPLETED
            result.output = {
                "alignment_rate": report.alignment_rate,
                "total_declarations": report.total_declarations,
                "total_entities": report.total_entities,
                "issues_count": len(report.issues),
                "by_severity": report.by_severity,
            }
            result.items_processed = report.total_declarations

        except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
            result.status = StepStatus.FAILED
            result.error = str(e)

        result.end_time = time.time()
        result.duration = result.end_time - result.start_time
        self._result = result
        return result


class BatchAlignStep(PipelineStep, BaseMembrane):
    """批量对齐步骤"""

    def __init__(
        self,
        items: list[BatchItem],
        parallel: bool = True,
        max_workers: int = 4,
        isolate_failures: bool = True,
    ):
        super().__init__("batch_align")
        self.items = items
        self.parallel = parallel
        self.max_workers = max_workers
        self.isolate_failures = isolate_failures

    def execute(self, context: dict, progress: ProgressInfo) -> StepResult:
        start_time = time.time()
        result = StepResult(
            step_name=self.name,
            status=StepStatus.RUNNING,
            start_time=start_time,
        )

        progress.total = len(self.items)
        results = []

        try:
            if self.parallel:
                results = self._execute_parallel()
            else:
                results = self._execute_sequential()

            # 统计结果
            completed = sum(1 for r in results if r.status == StepStatus.COMPLETED)
            failed = sum(1 for r in results if r.status == StepStatus.FAILED)

            result.items_processed = completed
            result.items_failed = failed
            result.status = StepStatus.COMPLETED

            # 汇总对齐率
            total_rate = 0.0
            count = 0
            for item in results:
                if item.result and hasattr(item.result, "alignment_rate"):
                    total_rate += item.result.alignment_rate
                    count += 1

            avg_rate = total_rate / count if count > 0 else 0.0

            result.output = BatchResult(
                total=len(self.items),
                completed=completed,
                failed=failed,
                skipped=0,
                results=results,
                duration=time.time() - start_time,
            )

            context["batch_alignment_results"] = results
            context["average_alignment_rate"] = avg_rate

        except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
            result.status = StepStatus.FAILED
            result.error = str(e)

        result.end_time = time.time()
        result.duration = result.end_time - result.start_time
        self._result = result
        return result

    def _execute_parallel(self) -> list[BatchItem]:
        """并行执行对齐"""
        results = []

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_item = {
                executor.submit(self._align_single, item): item for item in self.items
            }

            for future in as_completed(future_to_item):
                item = future_to_item[future]
                try:
                    aligned_item = future.result()
                    results.append(aligned_item)
                except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
                    if self.isolate_failures:
                        item.status = StepStatus.FAILED
                        item.error = str(e)
                        results.append(item)
                    else:
                        raise

        return results

    def _execute_sequential(self) -> list[BatchItem]:
        """顺序执行对齐"""
        results = []
        for item in self.items:
            try:
                aligned_item = self._align_single(item)
                results.append(aligned_item)
            except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
                if self.isolate_failures:
                    item.status = StepStatus.FAILED
                    item.error = str(e)
                    results.append(item)
                else:
                    raise
        return results

    def _align_single(self, item: BatchItem) -> BatchItem:
        """对齐单个项目"""
        item.status = StepStatus.RUNNING

        root = item.metadata.get("root", Path("."))
        engine = AlignmentEngine(root)

        # 如果已有扫描结果，直接分析
        if item.result and hasattr(item.result, "doc_ast_path"):
            report = engine.analyze(
                doc_ast_path=item.result.doc_ast_path,
                impl_manifest_path=item.result.impl_manifest_path,
            )
            item.result = report

        item.status = StepStatus.COMPLETED
        return item


class ValidateStep(PipelineStep, BaseMembrane):
    """验证步骤 - 使用 MetaValidateEngine 验证结果"""

    def __init__(self, threshold: float = 90.0):
        super().__init__("validate")
        self.threshold = threshold

    def execute(self, context: dict, progress: ProgressInfo) -> StepResult:
        start_time = time.time()
        result = StepResult(
            step_name=self.name,
            status=StepStatus.RUNNING,
            start_time=start_time,
        )

        try:
            alignment_report = context.get("alignment_report")

            if not alignment_report:
                raise ValueError("缺少对齐报告，请先执行 AlignStep")

            # 使用 MetaValidateEngine 验证
            validator = MetaValidateEngine()
            verification = validator.verify_alignment_result(alignment_report)

            # 更新上下文
            context["validation_result"] = verification

            result.status = StepStatus.COMPLETED
            result.output = {
                "verified": verification.is_valid,
                "confidence": verification.confidence_score.score
                if verification.confidence_score
                else 0,
                "false_positives": len(verification.false_positives)
                if verification.false_positives
                else 0,
                "false_negatives": len(verification.false_negatives)
                if verification.false_negatives
                else 0,
            }
            result.items_processed = 1

        except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
            result.status = StepStatus.FAILED
            result.error = str(e)

        result.end_time = time.time()
        result.duration = result.end_time - result.start_time
        self._result = result
        return result


class BatchValidateStep(PipelineStep, BaseMembrane):
    """批量验证步骤"""

    def __init__(
        self,
        items: list[BatchItem],
        threshold: float = 90.0,
        parallel: bool = True,
        max_workers: int = 4,
        isolate_failures: bool = True,
    ):
        super().__init__("batch_validate")
        self.items = items
        self.threshold = threshold
        self.parallel = parallel
        self.max_workers = max_workers
        self.isolate_failures = isolate_failures

    def execute(self, context: dict, progress: ProgressInfo) -> StepResult:
        start_time = time.time()
        result = StepResult(
            step_name=self.name,
            status=StepStatus.RUNNING,
            start_time=start_time,
        )

        progress.total = len(self.items)
        results = []

        try:
            if self.parallel:
                results = self._execute_parallel()
            else:
                results = self._execute_sequential()

            # 统计结果
            completed = sum(1 for r in results if r.status == StepStatus.COMPLETED)
            failed = sum(1 for r in results if r.status == StepStatus.FAILED)
            passed = sum(
                1
                for r in results
                if r.result and hasattr(r.result, "is_valid") and r.result.is_valid
            )

            result.items_processed = completed
            result.items_failed = failed
            result.status = StepStatus.COMPLETED
            result.output = {
                "total": len(self.items),
                "completed": completed,
                "failed": failed,
                "passed": passed,
                "pass_rate": (passed / completed * 100) if completed > 0 else 0,
            }

            context["batch_validation_results"] = results

        except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
            result.status = StepStatus.FAILED
            result.error = str(e)

        result.end_time = time.time()
        result.duration = result.end_time - result.start_time
        self._result = result
        return result

    def _execute_parallel(self) -> list[BatchItem]:
        """并行执行验证"""
        results = []

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_item = {
                executor.submit(self._validate_single, item): item for item in self.items
            }

            for future in as_completed(future_to_item):
                item = future_to_item[future]
                try:
                    validated_item = future.result()
                    results.append(validated_item)
                except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
                    if self.isolate_failures:
                        item.status = StepStatus.FAILED
                        item.error = str(e)
                        results.append(item)
                    else:
                        raise

        return results

    def _execute_sequential(self) -> list[BatchItem]:
        """顺序执行验证"""
        results = []
        for item in self.items:
            try:
                validated_item = self._validate_single(item)
                results.append(validated_item)
            except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
                if self.isolate_failures:
                    item.status = StepStatus.FAILED
                    item.error = str(e)
                    results.append(item)
                else:
                    raise
        return results

    def _validate_single(self, item: BatchItem) -> BatchItem:
        """验证单个项目"""
        item.status = StepStatus.RUNNING

        if item.result and hasattr(item.result, "alignment_rate"):
            validator = MetaValidateEngine()
            verification = validator.verify_alignment_result(item.result)
            item.result = verification
        else:
            item.status = StepStatus.SKIPPED
            item.error = "No alignment report to validate"

        item.status = StepStatus.COMPLETED
        return item


class EvolveStep(PipelineStep, BaseMembrane):
    """演化步骤 - 使用 MetaEvolveEngine 更新文档"""

    def __init__(self, auto_apply: bool = False):
        super().__init__("evolve")
        self.auto_apply = auto_apply

    def execute(self, context: dict, progress: ProgressInfo) -> StepResult:
        start_time = time.time()
        result = StepResult(
            step_name=self.name,
            status=StepStatus.RUNNING,
            start_time=start_time,
        )

        try:
            alignment_report = context.get("alignment_report")

            if not alignment_report:
                raise ValueError("缺少对齐报告，请先执行 AlignStep")

            # 使用 MetaEvolveEngine 分析并生成更新建议
            evolver = MetaEvolveEngine()

            # 为每个问题生成更新建议
            suggestions = []
            for issue in alignment_report.issues[:10]:  # 最多处理10个
                suggestion = evolver.generate_update_suggestion(
                    issue.declaration_name,
                    issue.category.value,
                    issue.description,
                )
                if suggestion:
                    suggestions.append(suggestion)

            # 更新上下文
            context["evolve_suggestions"] = suggestions

            result.status = StepStatus.COMPLETED
            result.output = {
                "suggestions_count": len(suggestions),
                "auto_apply": self.auto_apply,
            }
            result.items_processed = len(suggestions)

        except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
            result.status = StepStatus.FAILED
            result.error = str(e)

        result.end_time = time.time()
        result.duration = result.end_time - result.start_time
        self._result = result
        return result


class BatchEvolveStep(PipelineStep, BaseMembrane):
    """批量演化步骤"""

    def __init__(
        self,
        items: list[BatchItem],
        auto_apply: bool = False,
        parallel: bool = True,
        max_workers: int = 4,
        isolate_failures: bool = True,
    ):
        super().__init__("batch_evolve")
        self.items = items
        self.auto_apply = auto_apply
        self.parallel = parallel
        self.max_workers = max_workers
        self.isolate_failures = isolate_failures

    def execute(self, context: dict, progress: ProgressInfo) -> StepResult:
        start_time = time.time()
        result = StepResult(
            step_name=self.name,
            status=StepStatus.RUNNING,
            start_time=start_time,
        )

        progress.total = len(self.items)
        results = []

        try:
            if self.parallel:
                results = self._execute_parallel()
            else:
                results = self._execute_sequential()

            # 统计结果
            completed = sum(1 for r in results if r.status == StepStatus.COMPLETED)
            failed = sum(1 for r in results if r.status == StepStatus.FAILED)

            result.items_processed = completed
            result.items_failed = failed
            result.status = StepStatus.COMPLETED
            result.output = BatchResult(
                total=len(self.items),
                completed=completed,
                failed=failed,
                skipped=0,
                results=results,
                duration=time.time() - start_time,
            )

            context["batch_evolve_results"] = results

        except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
            result.status = StepStatus.FAILED
            result.error = str(e)

        result.end_time = time.time()
        result.duration = result.end_time - result.start_time
        self._result = result
        return result

    def _execute_parallel(self) -> list[BatchItem]:
        """并行执行演化"""
        results = []

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_item = {
                executor.submit(self._evolve_single, item): item for item in self.items
            }

            for future in as_completed(future_to_item):
                item = future_to_item[future]
                try:
                    evolved_item = future.result()
                    results.append(evolved_item)
                except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
                    if self.isolate_failures:
                        item.status = StepStatus.FAILED
                        item.error = str(e)
                        results.append(item)
                    else:
                        raise

        return results

    def _execute_sequential(self) -> list[BatchItem]:
        """顺序执行演化"""
        results = []
        for item in self.items:
            try:
                evolved_item = self._evolve_single(item)
                results.append(evolved_item)
            except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
                if self.isolate_failures:
                    item.status = StepStatus.FAILED
                    item.error = str(e)
                    results.append(item)
                else:
                    raise
        return results

    def _evolve_single(self, item: BatchItem) -> BatchItem:
        """演化单个项目"""
        item.status = StepStatus.RUNNING

        if item.result and hasattr(item.result, "issues"):
            evolver = MetaEvolveEngine()
            suggestions = []

            for issue in item.result.issues[:5]:
                suggestion = evolver.generate_update_suggestion(
                    issue.declaration_name,
                    issue.category.value,
                    issue.description,
                )
                if suggestion:
                    suggestions.append(suggestion)

            item.result = suggestions
        else:
            item.status = StepStatus.SKIPPED
            item.error = "No alignment report to evolve"

        item.status = StepStatus.COMPLETED
        return item


# ============================================================
# Doc Governance: Mechanism 2 — CI Gate Steps
# ============================================================

import re as _re

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    BaseMembrane = object  # type: ignore[misc,assignment]


class RootNamespaceStep(PipelineStep, BaseMembrane):
    """Gate: no UPPER_CASE.md files at docs/ root (except README.md).

    Flags any file at the top level of ``docs_root`` whose name matches
    ``[A-Z_]{2,}\\.md`` (legacy ALL-CAPS naming) — which is prohibited by
    the SharedBrain naming convention standard.
    """

    # Pattern for legacy UPPER_CASE filenames (2+ chars of A-Z / _)
    _UPPER_PATTERN = _re.compile(r"^[A-Z_]{2,}\.md$")

    def __init__(self, docs_root: Path | None = None):
        super().__init__("root_namespace")
        self.docs_root = docs_root

    def run(self, docs_root: Path) -> list[dict]:
        """Return a list of issue dicts for each offending file."""
        issues = []
        for md_file in sorted(docs_root.glob("*.md")):
            if md_file.name == "README.md":
                continue
            if self._UPPER_PATTERN.match(md_file.name):
                issues.append(
                    {
                        "rule": "root_namespace",
                        "severity": "medium",
                        "path": str(md_file),
                        "message": (
                            f"UPPER_CASE filename '{md_file.name}' at docs root is prohibited. "
                            "Rename to lowercase kebab-case."
                        ),
                    }
                )
        return issues

    def execute(self, context: dict, progress: ProgressInfo) -> StepResult:
        start_time = time.time()
        result = StepResult(
            step_name=self.name,
            status=StepStatus.RUNNING,
            start_time=start_time,
        )
        try:
            docs_root = self.docs_root or context.get("docs_root") or context.get("root", Path(".")) / "docs"
            docs_root = Path(docs_root)
            if docs_root.exists():
                issues = self.run(docs_root)
            else:
                issues = []
            result.status = StepStatus.COMPLETED
            result.output = {"issues": issues, "issue_count": len(issues)}
            context["root_namespace_issues"] = issues
        except (OSError, ValueError) as e:
            result.status = StepStatus.FAILED
            result.error = str(e)
        result.end_time = time.time()
        result.duration = result.end_time - result.start_time
        self._result = result
        return result


class SectionIndexStep(PipelineStep, BaseMembrane):
    """Gate: every docs/{NN}-*/ directory must contain README.md.

    Numbered section directories are structural entry points — they *require*
    an index file so that navigation is never broken.
    """

    _NUMBERED_DIR = _re.compile(r"^\d{2}-")

    def __init__(self, docs_root: Path | None = None):
        super().__init__("section_index")
        self.docs_root = docs_root

    def run(self, docs_root: Path) -> list[dict]:
        """Return a list of issue dicts for numbered dirs missing README.md."""
        issues = []
        for child in sorted(docs_root.iterdir()):
            if not child.is_dir():
                continue
            if not self._NUMBERED_DIR.match(child.name):
                continue
            readme = child / "README.md"
            if not readme.exists():
                issues.append(
                    {
                        "rule": "section_index",
                        "severity": "medium",
                        "path": str(child),
                        "message": (
                            f"Numbered section directory '{child.name}' is missing README.md. "
                            "Add a README.md index file."
                        ),
                    }
                )
        return issues

    def execute(self, context: dict, progress: ProgressInfo) -> StepResult:
        start_time = time.time()
        result = StepResult(
            step_name=self.name,
            status=StepStatus.RUNNING,
            start_time=start_time,
        )
        try:
            docs_root = self.docs_root or context.get("docs_root") or context.get("root", Path(".")) / "docs"
            docs_root = Path(docs_root)
            if docs_root.exists():
                issues = self.run(docs_root)
            else:
                issues = []
            result.status = StepStatus.COMPLETED
            result.output = {"issues": issues, "issue_count": len(issues)}
            context["section_index_issues"] = issues
        except (OSError, ValueError) as e:
            result.status = StepStatus.FAILED
            result.error = str(e)
        result.end_time = time.time()
        result.duration = result.end_time - result.start_time
        self._result = result
        return result


# ============================================================
# End Mechanism 2
# ============================================================


# ============================================================
# Doc Governance: Mechanism 3 — AGENTS.md Context Validation
# ============================================================


class AgentContextStep(PipelineStep, BaseMembrane):
    """Pipeline step: validate AGENTS.md presence in required directories.

    During the seeding phase issues are reported as warnings so that
    the pipeline does not block while the AGENTS.md network is being
    bootstrapped across the repo.
    """

    def __init__(self, root: Path | None = None) -> None:
        super().__init__("agent_context")
        self.root = root or Path(__file__).parent.parent.parent.parent

    def run(self, root: Path) -> list[dict]:
        """Return issue dicts for required directories that lack AGENTS.md."""
        from .context_compiler import find_missing_contexts

        missing = find_missing_contexts(root)
        issues = []
        for path in missing:
            rel = str(path.relative_to(root))
            issues.append(
                {
                    "rule": "AGENTS_MD_REQUIRED",
                    "severity": "warning",  # warning — seeding phase
                    "path": rel,
                    "message": f"Missing AGENTS.md in required directory: {rel}",
                }
            )
        return issues

    def execute(self, context: dict, progress: ProgressInfo) -> StepResult:
        start_time = time.time()
        result = StepResult(
            step_name=self.name,
            status=StepStatus.RUNNING,
            start_time=start_time,
        )
        try:
            root = self.root or context.get("root", Path("."))
            root = Path(root)
            issues = self.run(root)
            result.status = StepStatus.COMPLETED
            result.output = {"issues": issues, "issue_count": len(issues)}
            context["agent_context_issues"] = issues
        except (OSError, ValueError) as e:
            result.status = StepStatus.FAILED
            result.error = str(e)
        result.end_time = time.time()
        result.duration = result.end_time - result.start_time
        self._result = result
        return result


# ============================================================
# End Mechanism 3
# ============================================================
