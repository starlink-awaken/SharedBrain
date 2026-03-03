import sys
import uuid
from pathlib import Path
import json
import time
from dataclasses import dataclass
from typing import Dict, List, Optional, Any

# 注入路径
sys.path.insert(0, str(Path("/Volumes/Model/Workspace/SharedBrain") / "nucleus" / "Z-Microkernel" / "organs"))
sys.path.insert(0, str(Path("/Volumes/Model/Workspace/SharedBrain") / "nucleus" / "Z-Spore" / "init"))

from base_membrane import BaseMembrane

@dataclass
class TransferTask:
    """迁移任务"""
    task_id: str
    source_domain: str
    target_domain: str
    knowledge: Dict[str, Any]
    status: str
    progress: float = 0.0
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    created_at: float = None
    updated_at: float = None

@dataclass
class TransferResult:
    """迁移结果"""
    task_id: str
    status: str
    entities_transferred: int
    relations_transferred: int
    validation_passed: bool
    metrics: Dict[str, float]
    timestamp: float = None

class TransferOrchestrator(BaseMembrane):
    """迁移编排器"""
    
    def __init__(self, metadata_path: str):
        super().__init__(metadata_path=metadata_path)
        
        # 任务队列
        self.tasks: Dict[str, TransferTask] = {}
        
        # 任务状态
        self.pending_tasks: List[str] = []
        self.in_progress_tasks: List[str] = []
        self.completed_tasks: List[str] = []
        self.failed_tasks: List[str] = []
        
        # 统计
        self.total_tasks = 0
        self.total_transferred = 0
        self.total_failed = 0
        
        # 初始化数据库
        self._init_db()
        
    def _init_db(self):
        """初始化数据库"""
        import sqlite3
        db_path = str(Path(self._metadata_path).parent.parent / "data" / (Path(self._metadata_path).stem + ".db"))
        
        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA journal_mode=WAL")
        
        # 任务表
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS transfer_tasks (
                task_id TEXT PRIMARY KEY,
                source_domain TEXT NOT NULL,
                target_domain TEXT NOT NULL,
                knowledge TEXT NOT NULL,
                status TEXT NOT NULL,
                progress REAL NOT NULL,
                result TEXT,
                error TEXT,
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL
            )
        """
        )
        
        # 结果表
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS transfer_results (
                result_id TEXT PRIMARY KEY,
                task_id TEXT NOT NULL,
                status TEXT NOT NULL,
                entities_transferred INTEGER NOT NULL,
                relations_transferred INTEGER NOT NULL,
                validation_passed BOOLEAN NOT NULL,
                metrics TEXT NOT NULL,
                timestamp REAL NOT NULL
            )
        """
        )
        
        conn.commit()
        conn.close()
        
    def submit_transfer(self, source_domain: str, target_domain: str, knowledge: Dict[str, Any]) -> str:
        """提交迁移任务"""
        import uuid
        
        task_id = str(uuid.uuid4())
        
        task = TransferTask(
            task_id=task_id,
            source_domain=source_domain,
            target_domain=target_domain,
            knowledge=knowledge,
            status="pending",
            created_at=time.time(),
            updated_at=time.time()
        )
        
        self.tasks[task_id] = task
        self.pending_tasks.append(task_id)
        self.total_tasks += 1
        
        # 保存到数据库
        self._save_task(task)
        
        self._log(f"Transfer task submitted: {task_id} ({source_domain} -> {target_domain})")
        
        return task_id
        
    def execute_transfer(self, task_id: str) -> Optional[TransferResult]:
        """执行迁移任务"""
        import uuid
        
        if task_id not in self.tasks:
            return None
            
        task = self.tasks[task_id]
        
        # 更新任务状态
        task.status = "in_progress"
        task.progress = 0.0
        task.updated_at = time.time()
        
        if task_id in self.pending_tasks:
            self.pending_tasks.remove(task_id)
        self.in_progress_tasks.append(task_id)
        
        self._save_task(task)
        
        try:
            # 1. 知识提取（模拟）
            self._update_progress(task_id, 0.1)
            extracted = self._extract_knowledge(task.knowledge)
            
            # 2. 知识映射（模拟）
            self._update_progress(task_id, 0.4)
            mapped = self._map_knowledge(extracted, task.target_domain)
            
            # 3. 知识迁移（模拟）
            self._update_progress(task_id, 0.7)
            transferred = self._transfer_knowledge(mapped, task.target_domain)
            
            # 4. 验证（模拟）
            self._update_progress(task_id, 0.9)
            validation = self._validate_transfer(transferred, task.target_domain)
            
            # 5. 完成
            self._update_progress(task_id, 1.0)
            
            result = TransferResult(
                task_id=task_id,
                status="completed",
                entities_transferred=len(transferred.get("entities", [])),
                relations_transferred=len(transferred.get("relations", [])),
                validation_passed=validation["passed"],
                metrics=validation["metrics"],
                timestamp=time.time()
            )
            
            task.status = "completed"
            task.result = {
                "task_id": task_id,
                "status": "completed",
                "entities_transferred": result.entities_transferred,
                "relations_transferred": result.relations_transferred,
                "validation_passed": result.validation_passed,
                "metrics": result.metrics
            }
            task.updated_at = time.time()
            
            self.in_progress_tasks.remove(task_id)
            self.completed_tasks.append(task_id)
            self.total_transferred += 1
            
            # 保存结果
            self._save_result(result, task_id)
            self._save_task(task)
            
            self._log(f"Transfer completed: {task_id} (entities: {result.entities_transferred}, relations: {result.relations_transferred})")
            
            return result
            
        except Exception as e:
            task.status = "failed"
            task.error = str(e)
            task.updated_at = time.time()
            
            if task_id in self.in_progress_tasks:
                self.in_progress_tasks.remove(task_id)
            self.failed_tasks.append(task_id)
            self.total_failed += 1
            
            self._save_task(task)
            
            self._log(f"Transfer failed: {task_id} (error: {str(e)})")
            
            return None
            
    def batch_execute(self, task_ids: List[str]) -> List[TransferResult]:
        """批量执行迁移任务"""
        results = []
        
        for task_id in task_ids:
            result = self.execute_transfer(task_id)
            if result:
                results.append(result)
                
        return results
        
    def get_task(self, task_id: str) -> Optional[TransferTask]:
        """获取迁移任务"""
        return self.tasks.get(task_id)
        
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            "total_tasks": self.total_tasks,
            "pending_tasks": len(self.pending_tasks),
            "in_progress_tasks": len(self.in_progress_tasks),
            "completed_tasks": len(self.completed_tasks),
            "failed_tasks": len(self.failed_tasks),
            "total_transferred": self.total_transferred,
            "total_failed": self.total_failed,
            "success_rate": self.total_transferred / self.total_tasks if self.total_tasks > 0 else 0
        }
        
    def _update_progress(self, task_id: str, progress: float):
        """更新任务进度"""
        if task_id in self.tasks:
            task = self.tasks[task_id]
            task.progress = progress
            task.updated_at = time.time()
            self._save_task(task)
            
    def _extract_knowledge(self, knowledge: Dict[str, Any]) -> Dict[str, Any]:
        """提取知识（模拟）"""
        return knowledge
        
    def _map_knowledge(self, knowledge: Dict[str, Any], target_domain: str) -> Dict[str, Any]:
        """映射知识（模拟）"""
        return knowledge
        
    def _transfer_knowledge(self, knowledge: Dict[str, Any], target_domain: str) -> Dict[str, Any]:
        """迁移知识（模拟）"""
        return knowledge
        
    def _validate_transfer(self, knowledge: Dict[str, Any], target_domain: str) -> Dict[str, Any]:
        """验证迁移结果（模拟）"""
        return {
            "passed": True,
            "metrics": {
                "confidence": 1.0,
                "completeness": 1.0
            }
        }
        
    def _save_task(self, task: TransferTask):
        """保存任务到数据库"""
        import sqlite3
        db_path = str(Path(self._metadata_path).parent.parent / "data" / (Path(self._metadata_path).stem + ".db"))
        
        conn = sqlite3.connect(db_path)
        
        conn.execute(
            """
            INSERT OR REPLACE INTO transfer_tasks
            (task_id, source_domain, target_domain, knowledge, status, progress, result, error, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            task.task_id,
            task.source_domain,
            task.target_domain,
            json.dumps(task.knowledge),
            task.status,
            task.progress,
            json.dumps(task.result) if task.result else None,
            task.error,
            task.created_at,
            task.updated_at
        )
        )
        
        conn.commit()
        conn.close()
        
    def _save_result(self, result: TransferResult, task_id: str):
        """保存结果到数据库"""
        import sqlite3
        db_path = str(Path(self._metadata_path).parent.parent / "data" / (Path(self._metadata_path).stem + ".db"))
        
        conn = sqlite3.connect(db_path)
        
        conn.execute(
            """
            INSERT INTO transfer_results
            (result_id, task_id, status, entities_transferred, relations_transferred, validation_passed, metrics, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            str(uuid.uuid4()),
            task_id,
            result.status,
            result.entities_transferred,
            result.relations_transferred,
            result.validation_passed,
            json.dumps(result.metrics),
            result.timestamp
        )
        )
        
        conn.commit()
        conn.close()
        
    def _log(self, message: str):
        """记录日志"""
        print(f"[TransferOrchestrator] {message}")
        
    def ping(self) -> bool:
        """健康检查"""
        return True
        
    def validate_internal_state(self) -> None:
        """验证内部状态"""
        pass

print("✓ transfer_orchestrator.py regenerated")