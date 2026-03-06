import json
import logging
import time
import uuid
from abc import ABC, abstractmethod
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from .alignment_engine import AlignmentEngine
from .meta_evolve import MetaEvolveEngine
from .meta_validate import MetaValidateEngine

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for pipeline.py'
Tags:
- auto-metadata
---
"""

"""D-Logos Pipeline - 批量处理管道

提供高效的批量文档-代码对齐处理能力:
- Pipeline API 设计
- 并行扫描支持
- 100+ 文件批量处理
- 失败隔离机制
- 进度追踪
- 断点续传

Phase 3.2 Task 6: 批量处理能力
"""

_log = logging.getLogger(__name__)
# ============================================================
# 数据类型定义


# ============================================================
# 数据类型定义
# ============================================================


class StepStatus(Enum):
    """步骤执行状态"""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class PipelineStatus(Enum):
    """管道执行状态"""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


@dataclass
class StepResult:
    """步骤执行结果"""

    step_name: str
    status: StepStatus
    start_time: float
    end_time: float = 0.0
    duration: float = 0.0
    output: Any = None
    error: str | None = None
    items_processed: int = 0
    items_failed: int = 0

    def to_dict(self) -> dict:
        return {
            "step_name": self.step_name,
            "status": self.status.value,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration": self.duration,
            "output": str(self.output) if self.output else None,
            "error": self.error,
            "items_processed": self.items_processed,
            "items_failed": self.items_failed,
        }


@dataclass
class ProgressInfo:
    """进度信息"""

    total: int = 0
    completed: int = 0
    failed: int = 0
    skipped: int = 0
    current: str = ""

    @property
    def percentage(self) -> float:
        if self.total == 0:
            return 0.0
        return (self.completed / self.total) * 100

    def to_dict(self) -> dict:
        return {
            "total": self.total,
            "completed": self.completed,
            "failed": self.failed,
            "skipped": self.skipped,
            "current": self.current,
            "percentage": self.percentage,
        }


@dataclass
class PipelineState:
    """管道状态（用于断点续传）"""

    pipeline_id: str
    status: PipelineStatus
    start_time: float
    end_time: float = 0.0
    steps: dict[str, StepResult] = field(default_factory=dict)
    progress: ProgressInfo = field(default_factory=ProgressInfo)
    checkpoint_path: Path | None = None
    metadata: dict = field(default_factory=dict)

    def save(self):
        """保存状态到 checkpoint 文件"""
        if self.checkpoint_path:
            data = {
                "pipeline_id": self.pipeline_id,
                "status": self.status.value,
                "start_time": self.start_time,
                "end_time": self.end_time,
                "steps": {k: v.to_dict() for k, v in self.steps.items()},
                "progress": self.progress.to_dict(),
                "metadata": self.metadata,
            }
            self.checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
            self.checkpoint_path.write_text(
                json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
            )

    @classmethod
    def load(cls, checkpoint_path: Path) -> "PipelineState":
        """从 checkpoint 文件加载状态"""
        data = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        steps = {}
        for k, v in data.get("steps", {}).items():
            steps[k] = StepResult(
                step_name=v["step_name"],
                status=StepStatus(v["status"]),
                start_time=v["start_time"],
                end_time=v.get("end_time", 0),
                duration=v.get("duration", 0),
                error=v.get("error"),
                items_processed=v.get("items_processed", 0),
                items_failed=v.get("items_failed", 0),
            )
        progress = ProgressInfo(**data.get("progress", {}))
        return cls(
            pipeline_id=data["pipeline_id"],
            status=PipelineStatus(data["status"]),
            start_time=data["start_time"],
            end_time=data.get("end_time", 0),
            steps=steps,
            progress=progress,
            checkpoint_path=checkpoint_path,
            metadata=data.get("metadata", {}),
        )


@dataclass
class BatchItem:
    """批量处理项"""

    id: str
    path: Path
    doc_path: Path | None = None
    code_path: Path | None = None
    metadata: dict = field(default_factory=dict)
    result: Any = None
    error: str | None = None
    status: StepStatus = StepStatus.PENDING

    @classmethod
    def from_paths(cls, paths: list[Path]) -> list["BatchItem"]:
        """从路径列表创建批量项"""
        items = []
        for path in paths:
            item_id = str(uuid.uuid4())[:8]
            items.append(
                cls(
                    id=item_id,
                    path=path,
                )
            )
        return items


@dataclass
class BatchResult:
    """批量处理结果"""

    total: int
    completed: int
    failed: int
    skipped: int
    results: list[BatchItem]
    duration: float = 0.0

    def to_dict(self) -> dict:
        return {
            "total": self.total,
            "completed": self.completed,
            "failed": self.failed,
            "skipped": self.skipped,
            "duration": self.duration,
            "success_rate": (self.completed / self.total * 100) if self.total > 0 else 0,
        }


# ============================================================
# Pipeline 步骤基类
# ============================================================


class PipelineStep(ABC):
    """Pipeline 步骤基类"""

    def __init__(self, name: str):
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


class ScanStep(PipelineStep):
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


class BatchScanStep(PipelineStep):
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


class AlignStep(PipelineStep):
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


class BatchAlignStep(PipelineStep):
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


class ValidateStep(PipelineStep):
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


class BatchValidateStep(PipelineStep):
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


class EvolveStep(PipelineStep):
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


class BatchEvolveStep(PipelineStep):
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
# Pipeline 主类
# ============================================================


class Pipeline:
    """D-Logos 批量处理管道

    支持链式调用、并行处理、失败隔离、进度追踪和断点续传。

    Usage:
        pipeline = Pipeline(root_path)
        pipeline.add_step(ScanStep())
        pipeline.add_step(AlignStep())
        pipeline.add_step(ValidateStep())
        pipeline.add_step(EvolveStep())
        result = pipeline.run()

        # 或使用链式调用
        result = (Pipeline(root_path)
            .add_step(ScanStep())
            .add_step(AlignStep())
            .add_step(ValidateStep())
            .run())
    """

    def __init__(
        self,
        root: Path | str = Path("."),
        checkpoint_dir: Path | str | None = None,
        enable_checkpoint: bool = True,
        max_workers: int = 4,
    ):
        self.root = Path(root)
        self.checkpoint_dir = (
            Path(checkpoint_dir) if checkpoint_dir else self.root / ".dlogos" / "checkpoints"
        )
        self.enable_checkpoint = enable_checkpoint
        self.max_workers = max_workers

        self._steps: list[PipelineStep] = []
        self._state: PipelineState | None = None

    def add_step(self, step: PipelineStep) -> "Pipeline":
        """添加步骤（支持链式调用）"""
        self._steps.append(step)
        return self

    def remove_step(self, name: str) -> bool:
        """移除步骤"""
        for i, step in enumerate(self._steps):
            if step.name == name:
                self._steps.pop(i)
                return True
        return False

    def clear_steps(self):
        """清空所有步骤"""
        self._steps.clear()

    def run(
        self,
        resume: bool = False,
        progress_callback: Callable[[ProgressInfo], None] | None = None,
    ) -> PipelineState:
        """运行管道

        Args:
            resume: 是否从断点续传
            progress_callback: 进度回调函数

        Returns:
            PipelineState: 管道执行状态
        """
        # 初始化或恢复状态
        if resume and self._can_resume():
            self._state = self._load_checkpoint()
            if self._state and self._state.status == PipelineStatus.COMPLETED:
                _log.info("管道已完成，从头开始运行")
                self._state = self._create_state()
        else:
            self._state = self._create_state()

        context = {"root": self.root, "max_workers": self.max_workers}

        # 设置进度回调
        if progress_callback:
            for step in self._steps:
                step.set_progress_callback(progress_callback)

        try:
            self._state.status = PipelineStatus.RUNNING

            for step in self._steps:
                # 检查是否已跳过
                if step.name in self._state.steps:
                    prev_result = self._state.steps[step.name]
                    if prev_result.status == StepStatus.COMPLETED:
                        _log.info("跳过步骤: {step.name} (已完成)")
                        continue

                _log.info("\n{'='*50}")
                _log.info("执行步骤: {step.name}")
                _log.info("{'='*50}")

                # 执行步骤
                result = step.execute(context, self._state.progress)

                # 保存步骤结果
                self._state.steps[step.name] = result
                self._state.progress.current = step.name

                # 保存检查点
                if self.enable_checkpoint:
                    self._state.save()

                # 检查失败
                if result.status == StepStatus.FAILED:
                    _log.info("步骤失败: {step.name}")
                    _log.info("错误: {result.error}")
                    self._state.status = PipelineStatus.FAILED
                    break

            # 全部完成
            if self._state.status == PipelineStatus.RUNNING:
                self._state.status = PipelineStatus.COMPLETED
                self._state.end_time = time.time()

                # 清理检查点
                if self.enable_checkpoint and self._state.checkpoint_path:
                    self._state.checkpoint_path.unlink(missing_ok=True)

        except (TypeError, ValueError, AttributeError, RuntimeError, OSError) as e:
            self._state.status = PipelineStatus.FAILED
            self._state.metadata["error"] = str(e)
            _log.info("管道执行出错: {e}")

        # 最终保存
        if self.enable_checkpoint:
            self._state.save()

        return self._state

    def run_batch(
        self,
        items: list[BatchItem],
        steps: list[str] | None = None,
        progress_callback: Callable[[ProgressInfo], None] | None = None,
    ) -> BatchResult:
        """运行批量处理

        Args:
            items: 批量处理项
            steps: 要执行的步骤列表 (默认: ["scan", "align", "validate"])
            progress_callback: 进度回调

        Returns:
            BatchResult: 批量处理结果
        """
        steps = steps or ["scan", "align", "validate"]
        start_time = time.time()

        # 创建批量步骤
        batch_steps = []
        if "scan" in steps:
            batch_steps.append(
                BatchScanStep(
                    items=items,
                    parallel=True,
                    max_workers=self.max_workers,
                )
            )
        if "align" in steps:
            batch_steps.append(
                BatchAlignStep(
                    items=items,
                    parallel=True,
                    max_workers=self.max_workers,
                )
            )
        if "validate" in steps:
            batch_steps.append(
                BatchValidateStep(
                    items=items,
                    parallel=True,
                    max_workers=self.max_workers,
                )
            )
        if "evolve" in steps:
            batch_steps.append(
                BatchEvolveStep(
                    items=items,
                    parallel=True,
                    max_workers=self.max_workers,
                )
            )

        # 设置进度回调
        if progress_callback:
            for step in batch_steps:
                step.set_progress_callback(progress_callback)

        # 执行
        context = {"root": self.root, "max_workers": self.max_workers}
        progress = ProgressInfo(total=len(items))

        for step in batch_steps:
            result = step.execute(context, progress)

            if result.status == StepStatus.FAILED:
                _log.info("批量步骤失败: {step.name}")
                break

        duration = time.time() - start_time

        # 统计结果
        completed = sum(1 for i in items if i.status == StepStatus.COMPLETED)
        failed = sum(1 for i in items if i.status == StepStatus.FAILED)

        return BatchResult(
            total=len(items),
            completed=completed,
            failed=failed,
            skipped=0,
            results=items,
            duration=duration,
        )

    def _create_state(self) -> PipelineState:
        """创建新的管道状态"""
        pipeline_id = str(uuid.uuid4())
        checkpoint_path = None

        if self.enable_checkpoint:
            checkpoint_path = self.checkpoint_dir / f"pipeline_{pipeline_id}.json"
            self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

        return PipelineState(
            pipeline_id=pipeline_id,
            status=PipelineStatus.PENDING,
            start_time=time.time(),
            checkpoint_path=checkpoint_path,
        )

    def _can_resume(self) -> bool:
        """检查是否可以恢复"""
        if not self.enable_checkpoint:
            return False

        # 查找最新的检查点
        if not self.checkpoint_dir.exists():
            return False

        checkpoints = list(self.checkpoint_dir.glob("pipeline_*.json"))
        if not checkpoints:
            return False

        return True

    def _load_checkpoint(self) -> PipelineState | None:
        """加载检查点"""
        if not self.checkpoint_dir.exists():
            return None

        checkpoints = sorted(
            self.checkpoint_dir.glob("pipeline_*.json"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )

        if not checkpoints:
            return None

        try:
            state = PipelineState.load(checkpoints[0])
            _log.info("从检查点恢复: {state.pipeline_id}")
            _log.info("状态: {state.status.value}")
            return state
        except (json.JSONDecodeError, OSError, ValueError):
            _log.info("加载检查点失败: {e}")
            return None

    def get_progress(self) -> ProgressInfo:
        """获取当前进度"""
        return self._state.progress if self._state else ProgressInfo()

    def get_results(self) -> dict:
        """获取所有步骤的结果"""
        if not self._state:
            return {}

        return {name: result.to_dict() for name, result in self._state.steps.items()}


# ============================================================
# 便捷函数
# ============================================================


def create_scan_pipeline(
    root: Path | str = Path("."),
    docs_dir: Path | str | None = None,
    code_dir: Path | str | None = None,
    parallel: bool = True,
    max_workers: int = 4,
) -> Pipeline:
    """创建扫描管道"""
    pipeline = Pipeline(root, max_workers=max_workers)
    pipeline.add_step(
        ScanStep(
            docs_dir=Path(docs_dir) if docs_dir else None,
            code_dir=Path(code_dir) if code_dir else None,
            parallel=parallel,
            max_workers=max_workers,
        )
    )
    return pipeline


def create_full_pipeline(
    root: Path | str = Path("."),
    docs_dir: Path | str | None = None,
    code_dir: Path | str | None = None,
    validate_threshold: float = 90.0,
    evolve_auto_apply: bool = False,
    parallel: bool = True,
    max_workers: int = 4,
) -> Pipeline:
    """创建完整管道（扫描→对齐→验证→演化）"""
    pipeline = Pipeline(root, max_workers=max_workers)
    pipeline.add_step(
        ScanStep(
            docs_dir=Path(docs_dir) if docs_dir else None,
            code_dir=Path(code_dir) if code_dir else None,
            parallel=parallel,
            max_workers=max_workers,
        )
    )
    pipeline.add_step(AlignStep())
    pipeline.add_step(ValidateStep(threshold=validate_threshold))
    pipeline.add_step(EvolveStep(auto_apply=evolve_auto_apply))
    return pipeline


def process_batch(
    paths: list[Path],
    root: Path | str = Path("."),
    steps: list[str] | None = None,
    max_workers: int = 4,
    progress_callback: Callable[[ProgressInfo], None] | None = None,
) -> BatchResult:
    """便捷的批量处理函数

    Args:
        paths: 要处理的路径列表（支持100+文件）
        root: 根目录
        steps: 要执行的步骤
        max_workers: 最大并行数
        progress_callback: 进度回调

    Returns:
        BatchResult: 批量处理结果
    """
    # 创建批量项
    items = BatchItem.from_paths(paths)

    # 设置根目录
    for item in items:
        item.metadata["root"] = root

    # 创建并运行管道
    pipeline = Pipeline(root, max_workers=max_workers)
    return pipeline.run_batch(
        items=items,
        steps=steps,
        progress_callback=progress_callback,
    )
