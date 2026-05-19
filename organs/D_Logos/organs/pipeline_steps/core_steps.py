from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Core Steps ≡ Module
# 内涵 ≝ {Core, Steps}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, CoreSteps)}
# 功能 ⊢ {Core_Steps, Init_Core, Validate_Steps}
# =============================================================================

# ---
# domain: D-Logos
# layer: organ
# status: active
# ---

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from ..alignment_engine import AlignmentEngine
from ..pipeline_models import (
    BatchItem,
    BatchResult,
    ProgressInfo,
    StepResult,
    StepStatus,
)
from .base import PipelineStep


class ScanStep(PipelineStep):
    """扫描步骤 - 扫描文档和代码"""

    def __init__(
        self,
        docs_dir: Path | None = None,
        code_dir: Path | None = None,
        parallel: bool = True,
        max_workers: int = 4,
    ) -> None:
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


class BatchScanStep(PipelineStep):
    """批量扫描步骤 - 支持并行扫描多个文档/代码目录"""

    def __init__(
        self,
        items: list[BatchItem],
        parallel: bool = True,
        max_workers: int = 4,
        isolate_failures: bool = True,
    ) -> None:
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


class AlignStep(PipelineStep):
    """对齐步骤 - 分析文档-代码差异"""

    def __init__(self) -> None:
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


class BatchAlignStep(PipelineStep):
    """批量对齐步骤"""

    def __init__(
        self,
        items: list[BatchItem],
        parallel: bool = True,
        max_workers: int = 4,
        isolate_failures: bool = True,
    ) -> None:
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
