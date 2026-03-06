#!/usr/bin/env python3
"""
并行架构整合执行脚本

使用多进程并行执行 SharedBrain B-OS 的架构整合任务
"""

import multiprocessing as mp
import os
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

# 添加项目根目录到路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


@dataclass
class Task:
    """整合任务"""
    task_id: str
    task_type: str  # DELETE, MOVE, CHECK
    source: Path
    destination: Path | None = None
    description: str = ""


@dataclass
class TaskResult:
    """任务执行结果"""
    task_id: str
    success: bool
    message: str
    duration: float


class ParallelConsolidator:
    """并行架构整合执行器"""
    
    def __init__(self, dry_run: bool = True, workers: int = None):
        self.dry_run = dry_run
        self.project_root = PROJECT_ROOT
        self.workers = workers or max(1, mp.cpu_count() - 1)
        self.tasks: List[Task] = []
        self.results: List[TaskResult] = []
        
    def log(self, message: str, level: str = "INFO"):
        """记录操作"""
        prefix = "🔍 [DRY-RUN]" if self.dry_run else "✅ [EXECUTE]"
        timestamp = time.strftime("%H:%M:%S")
        print(f"{prefix} [{timestamp}] [{level}] {message}")
        
    def add_task(self, task: Task):
        """添加任务到队列"""
        self.tasks.append(task)
        
    def execute_task(self, task: Task) -> TaskResult:
        """执行单个任务"""
        start_time = time.time()
        
        try:
            if task.task_type == "DELETE":
                if self.dry_run:
                    message = f"[DRY-RUN] 将删除: {task.source.relative_to(self.project_root)}"
                    success = True
                else:
                    if task.source.exists():
                        if task.source.is_dir():
                            shutil.rmtree(task.source)
                        else:
                            task.source.unlink()
                        message = f"已删除: {task.source.relative_to(self.project_root)}"
                        success = True
                    else:
                        message = f"文件不存在: {task.source.relative_to(self.project_root)}"
                        success = False
                        
            elif task.task_type == "MOVE":
                if self.dry_run:
                    message = f"[DRY-RUN] 将移动: {task.source.relative_to(self.project_root)} → {task.destination.relative_to(self.project_root)}"
                    success = True
                else:
                    if task.source.exists():
                        task.destination.parent.mkdir(parents=True, exist_ok=True)
                        shutil.move(str(task.source), str(task.destination))
                        message = f"已移动: {task.source.relative_to(self.project_root)} → {task.destination.relative_to(self.project_root)}"
                        success = True
                    else:
                        message = f"源文件不存在: {task.source.relative_to(self.project_root)}"
                        success = False
                        
            elif task.task_type == "CHECK":
                exists = task.source.exists()
                if exists:
                    contents = list(task.source.iterdir()) if task.source.is_dir() else []
                    message = f"检查: {task.source.relative_to(self.project_root)} - 存在 ({len(contents)} 项)"
                else:
                    message = f"检查: {task.source.relative_to(self.project_root)} - 不存在"
                success = True
                
            else:
                message = f"未知任务类型: {task.task_type}"
                success = False
                
        except Exception as e:
            message = f"执行失败: {task.source.relative_to(self.project_root)} - {str(e)}"
            success = False
            
        duration = time.time() - start_time
        return TaskResult(
            task_id=task.task_id,
            success=success,
            message=message,
            duration=duration
        )
        
    def phase6_prepare_tasks(self):
        """Phase 6: 准备 Z-Microkernel 清理任务"""
        self.log("=== Phase 6: 准备 Z-Microkernel 清理任务 ===", "PHASE")
        
        # 6.1 删除旧目录
        old_dirs = [
            "nucleus/Z-Microkernel/core",
            "nucleus/Z-Microkernel/engine",
        ]
        
        for old_dir in old_dirs:
            dir_path = self.project_root / old_dir
            self.add_task(Task(
                task_id=f"delete_{old_dir.replace('/', '_')}",
                task_type="DELETE",
                source=dir_path,
                description=f"删除旧目录: {old_dir}"
            ))
            
        # 6.2 检查空目录
        check_dirs = [
            "nucleus/Z-Microkernel/config",
            "nucleus/Z-Microkernel/logging",
            "nucleus/Z-Microkernel/metrics",
            "nucleus/Z-Microkernel/security",
            "nucleus/Z-Microkernel/interfaces",
            "nucleus/Z-Microkernel/rules",
        ]
        
        for check_dir in check_dirs:
            dir_path = self.project_root / check_dir
            self.add_task(Task(
                task_id=f"check_{check_dir.replace('/', '_')}",
                task_type="CHECK",
                source=dir_path,
                description=f"检查目录: {check_dir}"
            ))
            
    def phase7_prepare_tasks(self):
        """Phase 7: 准备 organs 清理任务"""
        self.log("=== Phase 7: 准备 organs 清理任务 ===", "PHASE")
        
        organs_root = self.project_root / "organs"
        if not organs_root.exists():
            self.log("organs 目录不存在", "WARN")
            return
            
        # 7.1 删除空的 .py/ 目录
        py_dirs = [d for d in organs_root.iterdir() 
                   if d.is_dir() and d.name.endswith(".py")]
        
        for py_dir in py_dirs:
            contents = list(py_dir.iterdir())
            data_dirs = [c for c in contents if c.name == "data"]
            
            if len(contents) == 1 and data_dirs:
                data_contents = list(data_dirs[0].iterdir())
                if not data_contents:
                    self.add_task(Task(
                        task_id=f"delete_py_dir_{py_dir.name}",
                        task_type="DELETE",
                        source=py_dir,
                        description=f"删除空的 .py/ 目录: {py_dir.name}"
                    ))
                    
    def phase8_prepare_import_updates(self):
        """Phase 8: 准备导入路径更新任务"""
        self.log("=== Phase 8: 准备导入路径更新任务 ===", "PHASE")
        
        # 查找所有需要更新导入的 Python 文件
        d_domains = [
            "organs/D-Economy",
            "organs/D-Excretion",
            "organs/D-Execution",
            "organs/D-Gateway",
            "organs/D-Genesis",
            "organs/D-Immunity",
            "organs/D-Logos",
            "organs/D-Memory",
        ]
        
        for domain in d_domains:
            domain_path = self.project_root / domain
            if domain_path.exists():
                # 查找所有 Python 文件
                py_files = list(domain_path.rglob("*.py"))
                for py_file in py_files:
                    if "__pycache__" not in str(py_file):
                        self.add_task(Task(
                            task_id=f"check_imports_{py_file.relative_to(self.project_root)}",
                            task_type="CHECK",
                            source=py_file,
                            description=f"检查导入: {py_file.relative_to(self.project_root)}"
                        ))
                        
    def execute_parallel(self):
        """并行执行所有任务"""
        if not self.tasks:
            self.log("没有任务需要执行", "WARN")
            return
            
        self.log(f"开始并行执行 {len(self.tasks)} 个任务 (使用 {self.workers} 个进程)", "INFO")
        start_time = time.time()
        
        with ProcessPoolExecutor(max_workers=self.workers) as executor:
            # 提交所有任务
            future_to_task = {
                executor.submit(self.execute_task, task): task 
                for task in self.tasks
            }
            
            # 收集结果
            completed = 0
            for future in as_completed(future_to_task):
                task = future_to_task[future]
                try:
                    result = future.result()
                    self.results.append(result)
                    completed += 1
                    
                    # 显示进度
                    progress = (completed / len(self.tasks)) * 100
                    status = "✅" if result.success else "❌"
                    self.log(
                        f"[{completed}/{len(self.tasks)}] ({progress:.1f}%) {status} {result.message}",
                        "PROGRESS"
                    )
                    
                except Exception as e:
                    self.log(f"任务执行异常: {task.task_id} - {str(e)}", "ERROR")
                    
        total_duration = time.time() - start_time
        self.log(f"并行执行完成，耗时: {total_duration:.2f}秒", "INFO")
        
    def generate_report(self):
        """生成整合报告"""
        self.log("=== 生成整合报告 ===", "PHASE")
        
        report_path = self.project_root / "PARALLEL_CONSOLIDATION_REPORT.md"
        
        # 统计
        total_tasks = len(self.results)
        successful = sum(1 for r in self.results if r.success)
        failed = total_tasks - successful
        total_duration = sum(r.duration for r in self.results)
        avg_duration = total_duration / total_tasks if total_tasks > 0 else 0
        
        report_content = f"""# 并行架构整合执行报告

**执行时间**: {time.strftime("%Y-%m-%d %H:%M:%S")}
**模式**: {'DRY-RUN (预览)' if self.dry_run else 'EXECUTE (实际执行)'}
**并行进程数**: {self.workers}

## 执行统计

- 总任务数: {total_tasks}
- 成功: {successful} ({successful/total_tasks*100:.1f}%)
- 失败: {failed} ({failed/total_tasks*100:.1f}%)
- 总耗时: {total_duration:.2f}秒
- 平均耗时: {avg_duration:.3f}秒/任务

## 任务详情

### 成功的任务 ({successful})

"""
        
        for result in self.results:
            if result.success:
                report_content += f"- ✅ {result.message} ({result.duration:.3f}s)\n"
                
        if failed > 0:
            report_content += f"\n### 失败的任务 ({failed})\n\n"
            for result in self.results:
                if not result.success:
                    report_content += f"- ❌ {result.message} ({result.duration:.3f}s)\n"
                    
        report_content += f"""
## 性能分析

- 并行加速比: {total_duration / (sum(r.duration for r in self.results) / self.workers):.2f}x
- 最快任务: {min(r.duration for r in self.results):.3f}秒
- 最慢任务: {max(r.duration for r in self.results):.3f}秒

## 下一步

{'✅ 预览完成，使用 --execute 参数执行实际操作' if self.dry_run else '✅ 执行完成，请验证结果'}
"""
        
        if not self.dry_run:
            with open(report_path, "w", encoding="utf-8") as f:
                f.write(report_content)
            self.log(f"报告已保存到: {report_path}", "INFO")
        else:
            print("\n" + report_content)
            
    def run(self):
        """执行整合"""
        self.log(f"开始并行架构整合 (使用 {self.workers} 个进程)", "INFO")
        
        # 准备任务
        self.phase6_prepare_tasks()
        self.phase7_prepare_tasks()
        self.phase8_prepare_import_updates()
        
        # 并行执行
        self.execute_parallel()
        
        # 生成报告
        self.generate_report()
        
        self.log("并行架构整合完成", "INFO")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="SharedBrain B-OS 并行架构整合")
    parser.add_argument(
        "--execute",
        action="store_true",
        help="实际执行操作（默认为预览模式）"
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=None,
        help="并行进程数（默认为 CPU 核心数 - 1）"
    )
    
    args = parser.parse_args()
    
    consolidator = ParallelConsolidator(
        dry_run=not args.execute,
        workers=args.workers
    )
    consolidator.run()


if __name__ == "__main__":
    main()
