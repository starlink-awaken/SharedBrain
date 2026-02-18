import json
import logging
import os
import re
import subprocess
import sys
import time
import importlib
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add core systems to path for exception imports
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "08-infrastructure/02-systems/core"))

from exceptions import ModuleLoadError, PulseError

# Add config path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "08-infrastructure/02-systems/config"))
try:
    from config_manager import ConfigManager
except ImportError:
    ConfigManager = None  # Graceful fallback if config module not available

logger = logging.getLogger(__name__)


ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/governance"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/memory"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/pao"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/perception"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems"))


def _load_symbol(module_candidates: List[str], symbol: str):
    last_error: Optional[Exception] = None
    for module_name in module_candidates:
        try:
            module = importlib.import_module(module_name)
            if hasattr(module, symbol):
                return getattr(module, symbol)
        except Exception as exc:
            last_error = exc
    if last_error:
        raise ImportError(f"Cannot import {symbol}: {last_error}")
    raise ImportError(f"Cannot import {symbol}")


def _try_load_symbol(module_candidates: List[str], symbol: str):
    try:
        return _load_symbol(module_candidates, symbol)
    except Exception:
        return None


InSituGovernor = _load_symbol(["in_situ_governor", "in-situ-governor"], "InSituGovernor")
ActionIntent = _load_symbol(["in_situ_governor", "in-situ-governor"], "ActionIntent")
ActionStatus = _load_symbol(["in_situ_governor", "in-situ-governor"], "ActionStatus")
EventLogManager = _load_symbol(["event_log", "event-log"], "EventLogManager")
InterruptManager = _load_symbol(["interrupt_manager", "interrupt-manager"], "InterruptManager")
InterruptLevel = _load_symbol(["interrupt_manager", "interrupt-manager"], "InterruptLevel")
SystemHealthManager = _load_symbol(["health_manager", "health-manager"], "SystemHealthManager")

HybridMemoryProcessor = _try_load_symbol(["processor"], "HybridMemoryProcessor")
ContextEngineer = _try_load_symbol(["context_engineer", "context-engineer"], "ContextEngineer")
IntentPredictor = _try_load_symbol(["intent_predictor", "intent-predictor"], "IntentPredictor")
ArgusPerception = _try_load_symbol(
    ["perception.argus.argus_engine", "perception.argus.argus-engine"], "ArgusPerception"
)
DreamingMode = _try_load_symbol(["dreaming_mode", "dreaming-mode"], "DreamingMode")
PulseNotifier = _try_load_symbol(["pulse_notifier", "pulse-notifier"], "PulseNotifier")
ActiveSuggestionSystem = _try_load_symbol(
    ["active_suggestion", "active-suggestion"], "ActiveSuggestionSystem"
)


class _NoopProcessor:
    def __init__(self, *_args, **_kwargs):
        pass

    def process_pending(self):
        return None


class _NoopContextEngineer:
    def record_feedback(self, *_args, **_kwargs):
        return None


class _NoopPredictor:
    def predict_next_intent(self):
        return None


class _NoopArgus:
    def scan_external_world(self):
        return []


class _NoopDreaming:
    def enter_dream_state(self):
        return None


class _NoopNotifier:
    def notify(self, payload: Dict[str, Any]):
        logger.info(f"[Pulsar] Notification: {payload.get('msg', '')}")


class _NoopSuggestion:
    def check_for_stagnation(self):
        return None


import importlib.util


class NeuralPulsarDaemon:
    """神经脉冲守护进程 - SharedBrain 系统的自主心跳协调器。

    负责以固定间隔执行 5 阶段脉冲循环，维持系统的自主运行和演化：
    1. 感知（Sense）- 扫描环境和预测意图
    2. 对齐（Align）- 与治理系统对齐检查
    3. 行动（Act）- 执行内存同步和处理
    4. 评估（Eval）- 记录上下文效率和反馈
    5. 演化（Evolve）- 系统健康检查和优化建议

    Attributes:
        interval: 脉冲周期（秒），默认 300 秒
        pulse_counter: 整数脉冲计数器，用于周期性任务触发
        running: 守护进程运行状态标志
        governor: 治理系统实例
        memory: 事件日志管理器
        health_manager: 系统健康管理器
        interrupt_manager: 中断管理器

    Example:
        >>> daemon = NeuralPulsarDaemon(interval=300)
        >>> daemon.start()  # 启动守护进程
        >>> # ... 系统运行中 ...
        >>> daemon.stop()   # 优雅停止
    """

    def __init__(
        self, interval: Optional[int] = None, config: Optional[ConfigManager] = None
    ) -> None:
        """初始化神经脉冲守护进程。

        Args:
            interval: 脉冲周期，单位为秒。如果为 None，从配置文件读取
            config: 配置管理器实例。如果为 None，使用默认配置
        """
        self.root_dir = ROOT_DIR

        # 加载配置
        if config is None and ConfigManager is not None:
            try:
                self.config = ConfigManager(root_dir=self.root_dir)
                logger.info("Configuration loaded successfully")
            except Exception as e:
                logger.warning(f"Failed to load configuration: {e}. Using defaults.")
                self.config = None
        else:
            self.config = config

        # 使用配置或默认值
        if interval is not None:
            self.interval = interval
        elif self.config is not None:
            self.interval = self.config.get("pulsar.interval", default=300)
        else:
            self.interval = 300

        # 路径配置
        if self.config is not None:
            try:
                self.event_db_path = str(self.config.get_path("pulsar.paths.event_db"))
            except Exception:
                self.event_db_path = self._resolve_path("07-memory/02-state/event_log.db")
        else:
            self.event_db_path = self._resolve_path("07-memory/02-state/event_log.db")
        self.governor = InSituGovernor()
        self.memory = EventLogManager(db_path=self.event_db_path)
        self.processor = (
            HybridMemoryProcessor(self.memory) if HybridMemoryProcessor else _NoopProcessor()
        )
        self.context_eng = ContextEngineer() if ContextEngineer else _NoopContextEngineer()
        # Explicitly load IntentPredictor to avoid dynamic loading issues
        try:
            sys.path.append(str(self.root_dir / "08-infrastructure/02-systems/neural-link"))
            from predictor import IntentPredictor as RealPredictor

            self.intent_predictor = RealPredictor()
        except Exception as e:
            logger.warning(f"[Pulsar] Failed to load real IntentPredictor: {e}")
            self.intent_predictor = _NoopPredictor()
        self.argus = ArgusPerception() if ArgusPerception else _NoopArgus()
        self.dreamer = DreamingMode() if DreamingMode else _NoopDreaming()
        self.notifier = PulseNotifier() if PulseNotifier else _NoopNotifier()
        self.suggester = ActiveSuggestionSystem() if ActiveSuggestionSystem else _NoopSuggestion()
        self.health_manager = SystemHealthManager()
        self.health_manager.db_path = self.event_db_path
        self.health_manager.archive_dir = self._resolve_path("07-memory/06-archive")
        os.makedirs(self.health_manager.archive_dir, exist_ok=True)
        self.interrupt_manager = InterruptManager(
            queue_path=self._resolve_path("07-memory/02-state/interrupt_queue.json")
        )
        self.running = False
        self.pulse_counter = 0  # 🔧 FIX P0-1: Track pulse cycles as integer

        # 使用配置或默认路径
        if self.config is not None:
            try:
                self.matrix_path = str(self.config.get_path("pulsar.paths.matrix_data"))
                self.bulletin_path = str(self.config.get_path("pulsar.paths.bulletin"))
                archive_dir = str(self.config.get_path("pulsar.paths.archive_dir"))
                interrupt_queue = str(self.config.get_path("pulsar.paths.interrupt_queue"))
            except Exception as e:
                logger.warning(f"Failed to get paths from config: {e}. Using defaults.")
                self.matrix_path = self._resolve_path(
                    "08-infrastructure/02-systems/matrix/matrix_data.json"
                )
                self.bulletin_path = self._resolve_path("08-infrastructure/01-hive/Bulletin.md")
        else:
            self.matrix_path = self._resolve_path(
                "08-infrastructure/02-systems/matrix/matrix_data.json"
            )
            self.bulletin_path = self._resolve_path("08-infrastructure/01-hive/Bulletin.md")

        self.last_cycle_started: Optional[float] = None

        self._load_subsystems()

    def _load_subsystems(self) -> None:
        self.debate_manager = self._load_module(
            "debate_manager", "05-actors/05-council/debate-manager.py", "DebateManager"
        )
        self.consolidator = self._load_module(
            "consolidator",
            "08-infrastructure/02-systems/memory/consolidator.py",
            "MemoryConsolidator",
        )
        self.zeroclaw = self._load_module(
            "zeroclaw", "08-infrastructure/03-core/zeroclaw.py", "ZeroClaw"
        )
        self.ui_generator = self._load_module(
            "ui_generator",
            "08-infrastructure/02-systems/dashboard/ui_1_generator.py",
            "UI1Generator",
        )

        self.consolidator = self._load_module(
            "consolidator",
            "08-infrastructure/02-systems/memory/consolidator.py",
            "MemoryConsolidator",
        )
        self.zeroclaw = self._load_module(
            "zeroclaw", "08-infrastructure/03-core/zeroclaw.py", "ZeroClaw"
        )
        self.ui_generator = self._load_module(
            "ui_generator",
            "08-infrastructure/02-systems/dashboard/ui_1_generator.py",
            "UI1Generator",
        )

        self.consolidator = self._load_module(
            "consolidator",
            "08-infrastructure/02-systems/memory/consolidator.py",
            "MemoryConsolidator",
        )
        self.zeroclaw = self._load_module(
            "zeroclaw", "08-infrastructure/03-core/zeroclaw.py", "ZeroClaw"
        )

        self.consolidator = self._load_module(
            "consolidator",
            "08-infrastructure/02-systems/memory/consolidator.py",
            "MemoryConsolidator",
        )
        self.zeroclaw = self._load_module(
            "zeroclaw", "08-infrastructure/03-core/zeroclaw.py", "ZeroClaw"
        )

    def _load_module(self, name: str, path: str, class_name: str) -> Optional[Any]:
        """动态加载模块并实例化指定类。

        Args:
            name: 模块名称，用于标识
            path: 模块文件的相对路径
            class_name: 要实例化的类名

        Returns:
            实例化的对象，如果加载失败则返回 None

        Note:
            使用 importlib 动态加载，失败时会打印错误信息但不抛出异常。
        """
        try:
            full_path = Path(self.root_dir) / path
            if not full_path.exists():
                logger.warning(f"Module file not found: {full_path}")
                return None

            spec = importlib.util.spec_from_file_location(name, full_path)
            if spec is None:
                logger.error(f"Failed to create module spec for {name}")
                return None

            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)

            if not hasattr(mod, class_name):
                logger.error(f"Class {class_name} not found in module {name}")
                return None

            return getattr(mod, class_name)()

        except ImportError as e:
            logger.error(f"Import error loading {name}: {e}")
            return None
        except AttributeError as e:
            logger.error(f"Attribute error in {name}: {e}")
            return None
        except Exception as e:
            logger.exception(f"Unexpected error loading {name}: {e}")
            return None

    def start(self) -> None:
        """启动神经脉冲守护进程。

        进入主循环，每隔 interval 秒执行一次脉冲周期。
        按 Ctrl+C 可以优雅停止守护进程。

        Raises:
            KeyboardInterrupt: 用户中断时优雅停止
        """
        logger.info(f"[Pulsar] Starting Neural Pulsar Daemon (Interval: {self.interval}s)...")
        self.running = True
        while self.running:
            try:
                self._pulse_cycle()
            except KeyboardInterrupt:
                self.stop()
            except Exception as e:
                logger.error(f"[Pulsar] Cycle Error: {e}")

            time.sleep(self.interval)

    def stop(self) -> None:
        """停止神经脉冲守护进程。

        设置运行标志为 False，主循环将在当前周期结束后退出。
        """
        logger.info("[Pulsar] Stopping Daemon...")
        self.running = False

    def _pulse_cycle(self) -> None:
        """执行一次完整的 5 阶段脉冲周期。

        脉冲周期包含以下阶段：
        1. P1-Sense: 感知环境，扫描外部世界，预测下一个意图
        2. P2-Align: 与治理系统对齐，检查 R/T/I 约束
        3. P3-Act: 执行内存同步和处理
        4. P4-Eval: 评估上下文效率，运行系统审计
        5. P5-Evolve: 记忆整合，梦境状态，主动建议

        Note:
            - 使用 pulse_counter 而非 cycle_id 进行模运算（P0-1 修复）
            - 治理系统可能会 PREEMPT 或 BLOCK 脉冲周期
            - 降级模式下会跳过部分非关键操作
        """
        # 🎯 P0-1 Fix: Increment pulse counter for modulo operations
        self.pulse_counter += 1

        cycle_started = time.time()
        cycle_id = self.memory.append_event(
            "pulse_start",
            {
                "timestamp": cycle_started,
                "interval_seconds": self.interval,
            },
        )
        logger.debug(f"\n--- Pulse Cycle {cycle_id} (counter={self.pulse_counter}) ---")

        drift_seconds = 0.0
        if self.last_cycle_started is not None:
            expected_next = self.last_cycle_started + self.interval
            drift_seconds = max(0.0, cycle_started - expected_next)
            if drift_seconds > 30:
                self.interrupt_manager.raise_interrupt(
                    InterruptLevel.INT1,
                    "NeuralPulsarDaemon",
                    {
                        "msg": "Rule-T drift exceeded 30 seconds, calibration required",
                        "drift_seconds": round(drift_seconds, 2),
                    },
                )
        self.last_cycle_started = cycle_started

        logger.debug("[P1] Sensing environment...")
        sensed_state = self._sense_environment(drift_seconds)
        self.memory.append_event("system_sense", sensed_state)

        preemption = self.interrupt_manager.check_for_preemption(3)
        if preemption and int(preemption.get("level", 3)) <= 1:
            logger.warning(
                f"[P1] Preempted by INT{preemption.get('level')} from {preemption.get('source', 'unknown')}"
            )
            self.memory.append_event(
                "pulse_preempted",
                {
                    "interrupt": preemption,
                    "cycle_id": cycle_id,
                },
            )
            self.notifier.notify(preemption.get("payload", {}))
            return

        context_load = float(sensed_state.get("context_load", 0.0))
        degradation_level = self.health_manager.get_degradation_level(context_load)
        if degradation_level >= 3:
            logger.warning("[P1] Rule-R RC3 detected, triggering emergency compact")
            self.health_manager.handle_emergency()
            self.memory.append_event(
                "pulse_emergency_stop",
                {
                    "cycle_id": cycle_id,
                    "context_load": context_load,
                },
            )
            return

        external_findings = self.argus.scan_external_world()
        if external_findings:
            self.memory.append_event(
                "external_perception",
                {
                    "count": len(external_findings),
                    "sample": [f.get("title", "") for f in external_findings[:3]],
                },
            )

        prediction = None
        try:
            if self.intent_predictor and not isinstance(self.intent_predictor, _NoopPredictor):
                prediction = self.intent_predictor.predict({"content": "system_pulse"})
        except Exception as e:
            logger.error(f"[P1] Intent prediction failed: {e}")

        if prediction and isinstance(prediction, dict) and prediction.get("confidence", 0) > 0.5:
            cmd = prediction.get("command", prediction.get("intent", "unknown"))
            logger.info(
                f"[P1] Intent Predicted: '{cmd}' (confidence: {prediction['confidence']:.2f})"
            )
            self.memory.append_event(
                "intent_prediction",
                {
                    "predicted": prediction.command,
                    "confidence": prediction.confidence,
                    "source": prediction.source,
                    "trajectory": prediction.trajectory,
                },
            )

        intent = ActionIntent(
            id=f"pulse-{cycle_id}",
            actor="NeuralPulsar",
            target_path="08-infrastructure/02-systems/pao/neural-pulsar-daemon.py",
            operation="execute",
            target_layer=4,
            reversible=True,
            priority=3,
        )
        status = self.governor.pre_action_intercept(intent, actor_layer=3)
        if status == ActionStatus.PREEMPTED:
            logger.warning("[P2] Pulse preempted by Rule-I")
            self.memory.append_event(
                "pulse_preempted", {"cycle_id": cycle_id, "source": "governor"}
            )
            return
        if status == ActionStatus.BLOCKED:
            logger.warning("[P2] Pulse blocked by governor")
            self.memory.append_event("pulse_blocked", {"cycle_id": cycle_id})
            return
        degraded_mode = degradation_level >= 2 or status == ActionStatus.DEGRADED

        logger.debug("[P3] Executing memory sync...")
        if degraded_mode:
            self.memory.append_event(
                "memory_sync_skipped",
                {
                    "cycle_id": cycle_id,
                    "reason": "degraded_mode",
                },
            )
        else:
            self.processor.process_pending()

        logger.debug("[P4] Evaluating context efficiency...")
        self.context_eng.record_feedback(
            "default_task",
            not degraded_mode,
            f"Pulse context_load={context_load:.2f}, drift={drift_seconds:.2f}",
        )

        logger.debug("[P4] Running system hygiene audit...")
        try:
            subprocess.run(
                ["python3", self._resolve_path("10-support/01-scripts/hygiene-check.py")],
                check=False,
                capture_output=True,
            )
        except Exception as e:
            logger.error(f"[Pulsar] Hygiene audit failed: {e}")

        if (
            self.pulse_counter % 5 == 0
        ):  # 🔧 FIX P0-1: Use pulse_counter instead of cycle_id (string)
            logger.debug("[P4] Running Task Scanner (RFC-009)...")
            try:
                subprocess.run(
                    ["python3", self._resolve_path("10-support/01-scripts/task-scanner.py")],
                    check=False,
                    capture_output=True,
                    timeout=30,  # 🔧 Prevent zombie processes
                )
            except Exception as e:
                logger.error(f"[Pulsar] Task Scanner failed: {e}")

        if self.consolidator:
            logger.debug("[P4] Consolidating memory...")
            try:
                self.consolidator.consolidate_daily()
            except Exception as e:
                logger.error(f"[Pulsar] Consolidation failed: {e}")

        if self.zeroclaw:
            logger.debug("[P4] Running ZeroClaw self-healing...")
            try:
                self.zeroclaw.scan_and_heal()
            except Exception as e:
                logger.error(f"[P4] ZeroClaw failed: {e}")

        if self.ui_generator:
            logger.debug("[P4] Generating UI-1 Dashboard...")
            try:
                self.ui_generator.generate()
            except Exception as e:
                logger.error(f"[P4] UI-1 failed: {e}")

        logger.debug("[P5] Evolution engine...")
        self._evolve_system(sensed_state, external_findings, prediction)

        if not degraded_mode:
            self.dreamer.enter_dream_state()

        self.suggester.check_for_stagnation()

        pending_interrupts = self.interrupt_manager.check_for_preemption(3)
        if pending_interrupts and int(pending_interrupts.get("level", 3)) == 2:
            self.notifier.notify(pending_interrupts.get("payload", {}))

        self.memory.append_event(
            "pulse_end",
            {
                "cycle_id": cycle_id,
                "status": "degraded" if degraded_mode else "success",
                "duration_seconds": round(time.time() - cycle_started, 3),
            },
        )

    def _sense_environment(self, drift_seconds: float) -> Dict[str, Any]:
        """感知系统环境状态。

        收集事件统计、矩阵状态、系统负载等犯境信息。

        Args:
            drift_seconds: 从上次周期开始到现在的漂移时间（秒）

        Returns:
            包含环境状态的字典，包括时间戳、上下文负载、资源状态等
        """
        event_stats = self._event_stats()
        matrix_summary = self._matrix_summary()
        bulletin_ts = self._read_bulletin_timestamp()
        load_avg = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0

        context_load = self._compute_context_load(event_stats, matrix_summary)

        return {
            "timestamp": time.time(),
            "drift_seconds": round(drift_seconds, 3),
            "context_load": round(context_load, 4),
            "resource": {
                "load_avg_1m": round(load_avg, 3),
                "event_db_size_bytes": event_stats.get("db_size_bytes", 0),
            },
            "memory": event_stats,
            "matrix": matrix_summary,
            "bulletin_last_activity": bulletin_ts,
        }

    def _event_stats(self) -> Dict[str, Any]:
        """获取事件日志统计信息。

        Returns:
            包含总事件数、待处理事件数、数据库大小等的字典
        """
        events = self.memory.read_all_events()
        total = len(events)
        pending = sum(1 for ev in events if ev.get("status") in {"pending", "frozen"})
        synced = sum(1 for ev in events if ev.get("status") == "synced")

        event_types: Dict[str, int] = {}
        timestamps: List[float] = []
        for ev in events:
            ev_type = str(ev.get("type", "unknown"))
            event_types[ev_type] = event_types.get(ev_type, 0) + 1
            ts = ev.get("timestamp")
            if isinstance(ts, (int, float)):
                timestamps.append(float(ts))

        timestamps = sorted(timestamps)[-20:]
        avg_interval = 0.0
        if len(timestamps) > 1:
            gaps = [timestamps[i] - timestamps[i - 1] for i in range(1, len(timestamps))]
            avg_interval = sum(gaps) / len(gaps)

        db_path = getattr(self.memory, "db_path", "07-memory/02-state/event_log.db")
        db_size_bytes = os.path.getsize(db_path) if os.path.exists(db_path) else 0

        return {
            "total_events": total,
            "pending_events": pending,
            "synced_events": synced,
            "sync_rate": round((synced / total) if total else 1.0, 4),
            "event_types": event_types,
            "avg_event_interval_seconds": round(avg_interval, 3),
            "db_size_bytes": db_size_bytes,
        }

    def _matrix_summary(self) -> Dict[str, Any]:
        """获取矩阵状态摘要。

        分析矩阵中的节点和关系，识别低成熟度节点。

        Returns:
            包含节点总数、关系总数、低成熟度节点等信息的字典
        """
        matrix = self._load_matrix()
        nodes = matrix.get("nodes", []) if isinstance(matrix, dict) else []
        relations = matrix.get("relations", []) if isinstance(matrix, dict) else []

        low_nodes: List[Dict[str, Any]] = []
        for node in nodes:
            maturity = self._node_maturity(node, relations)
            if maturity < 70:
                low_nodes.append(
                    {
                        "id": node.get("id"),
                        "pillar": node.get("pillar"),
                        "maturity": maturity,
                    }
                )

        low_nodes = sorted(low_nodes, key=lambda item: item["maturity"])
        return {
            "total_nodes": len(nodes),
            "total_relations": len(relations),
            "low_maturity_count": len(low_nodes),
            "low_maturity_nodes": low_nodes[:10],
        }

    def _compute_context_load(
        self, event_stats: Dict[str, Any], matrix_summary: Dict[str, Any]
    ) -> float:
        """计算系统上下文负载。

        基于待处理事件比例、数据库大小和低成熟度节点比例计算。

        Args:
            event_stats: 事件统计信息
            matrix_summary: 矩阵摘要信息

        Returns:
            0.0 到 1.0 之间的上下文负载值
        """
        total_events = max(int(event_stats.get("total_events", 0)), 1)
        pending_events = int(event_stats.get("pending_events", 0))
        pending_ratio = pending_events / total_events

        db_size_ratio = min(1.0, int(event_stats.get("db_size_bytes", 0)) / (100 * 1024 * 1024))

        total_nodes = max(int(matrix_summary.get("total_nodes", 0)), 1)
        low_ratio = int(matrix_summary.get("low_maturity_count", 0)) / total_nodes

        return min(1.0, pending_ratio * 0.45 + db_size_ratio * 0.35 + low_ratio * 0.20)

    def _read_bulletin_timestamp(self) -> float:
        """读取公告板最后活动时间戳。

        从公告板文件中提取最后一条记录的时间戳。

        Returns:
            Unix 时间戳（浮点数），如果读取失败则返回 0.0
        """
        if not os.path.exists(self.bulletin_path):
            return 0.0

        try:
            with open(self.bulletin_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
            for line in reversed(lines):
                m = re.search(r"\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\]", line)
                if m:
                    return time.mktime(time.strptime(m.group(1), "%Y-%m-%d %H:%M:%S"))
        except OSError as e:
            logger.warning(f"Failed to read bulletin file: {e}")
            return 0.0
        except ValueError as e:
            logger.warning(f"Failed to parse bulletin timestamp: {e}")
            return 0.0
        except Exception as e:
            logger.exception("Unexpected error reading bulletin timestamp")
            return 0.0
        return 0.0

    def _evolve_system(
        self,
        sensed_state: Dict[str, Any],
        external_findings: List[Dict[str, Any]],
        prediction: Optional[Any],
    ) -> None:
        try:
            metrics = self._compute_metrics(sensed_state, external_findings, prediction)
            self._update_matrix(metrics)
            self.memory.append_event(
                "system_evolution",
                {
                    "metrics": metrics,
                    "timestamp": datetime.now().isoformat(),
                },
            )
            logger.info(f"[P5] Evolution: {json.dumps(metrics, ensure_ascii=False)}")
        except Exception as e:
            logger.exception(f"[P5] Evolution failed")

    def _compute_metrics(
        self,
        sensed_state: Dict[str, Any],
        external_findings: List[Dict[str, Any]],
        prediction: Optional[Any],
    ) -> Dict[str, Any]:
        memory_state = sensed_state.get("memory", {})
        matrix_state = sensed_state.get("matrix", {})

        prediction_confidence = 0.0
        prediction_source = "none"
        if prediction is not None:
            prediction_confidence = float(getattr(prediction, "confidence", 0.0) or 0.0)
            prediction_source = str(getattr(prediction, "source", "unknown"))

        return {
            "total_events": int(memory_state.get("total_events", 0)),
            "synced_events": int(memory_state.get("synced_events", 0)),
            "pending_events": int(memory_state.get("pending_events", 0)),
            "sync_rate": float(memory_state.get("sync_rate", 1.0)),
            "event_types": memory_state.get("event_types", {}),
            "avg_event_interval_seconds": float(
                memory_state.get("avg_event_interval_seconds", 0.0)
            ),
            "context_load": float(sensed_state.get("context_load", 0.0)),
            "drift_seconds": float(sensed_state.get("drift_seconds", 0.0)),
            "low_maturity_nodes": int(matrix_state.get("low_maturity_count", 0)),
            "external_findings": len(external_findings or []),
            "prediction_confidence": round(prediction_confidence, 4),
            "prediction_source": prediction_source,
            "timestamp": time.time(),
        }

    def _update_matrix(self, metrics: Dict[str, Any]) -> None:
        """更新系统矩阵。

        将当前周期的指标记录到矩阵文件中。

        Args:
            metrics: 包含各种系统指标的字典
        """
        matrix = self._load_matrix()
        if not matrix:
            matrix = {"nodes": [], "relations": []}

        nodes = matrix.get("nodes", [])
        relations = matrix.get("relations", [])

        degree_map: Dict[str, int] = {}
        for relation in relations:
            source = str(relation.get("source", ""))
            target = str(relation.get("target", ""))
            if source:
                degree_map[source] = degree_map.get(source, 0) + 1
            if target:
                degree_map[target] = degree_map.get(target, 0) + 1

        infra_nodes = [node for node in nodes if node.get("pillar") == 8]
        if not infra_nodes and nodes:
            infra_nodes = [nodes[0]]

        sync_rate = float(metrics.get("sync_rate", 1.0))
        context_load = float(metrics.get("context_load", 0.0))
        drift_seconds = float(metrics.get("drift_seconds", 0.0))

        for node in infra_nodes:
            node_id = str(node.get("id", ""))
            base = self._node_maturity(node, relations)
            delta = 0

            if sync_rate >= 0.9:
                delta += 4
            elif sync_rate >= 0.75:
                delta += 1
            else:
                delta -= 4

            if context_load >= 0.9:
                delta -= 5
            elif context_load >= 0.75:
                delta -= 2
            else:
                delta += 1

            if drift_seconds > 30:
                delta -= 2

            connectivity_bonus = min(4, degree_map.get(node_id, 0))
            evolved = max(0, min(100, int(round(base + delta + connectivity_bonus * 0.5))))
            node["maturity"] = evolved
            node["last_evolved"] = datetime.now().isoformat()
            node["metrics"] = metrics

        matrix["nodes"] = nodes

        for relation in relations:
            relation["frequency"] = int(relation.get("frequency", 0)) + int(
                metrics.get("external_findings", 0) > 0
            )
            relation["strength"] = round(min(2.0, float(relation.get("strength", 1.0)) + 0.01), 3)

        matrix["relations"] = relations

        with open(self.matrix_path, "w", encoding="utf-8") as f:
            json.dump(matrix, f, indent=2, ensure_ascii=False)

        avg_maturity = 0
        if infra_nodes:
            avg_maturity = int(
                sum(int(node.get("maturity", 0)) for node in infra_nodes) / len(infra_nodes)
            )
        logger.info(f"[P5] Matrix updated (infra maturity: {avg_maturity}/100)")

    def _load_matrix(self) -> Dict[str, Any]:
        """加载系统矩阵数据。

        Returns:
            矩阵数据字典，包含 nodes 和 relations
        """
        if not os.path.exists(self.matrix_path):
            return {"nodes": [], "relations": []}
        try:
            with open(self.matrix_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                return data
        except Exception:
            return {"nodes": [], "relations": []}
        return {"nodes": [], "relations": []}

    def _node_maturity(self, node: Dict[str, Any], relations: List[Dict[str, Any]]) -> int:
        raw = node.get("maturity")
        if isinstance(raw, (int, float)):
            return int(max(0, min(100, raw)))

        status = str(node.get("status", "ACTIVE")).upper()
        base = 70 if status == "ACTIVE" else 45

        node_id = str(node.get("id", ""))
        degree = 0
        for relation in relations:
            if relation.get("source") == node_id or relation.get("target") == node_id:
                degree += 1

        return int(max(0, min(100, base + min(20, degree * 5))))

    def _resolve_path(self, path_value: str) -> str:
        path = Path(path_value)
        if path.is_absolute():
            return str(path)
        return str((self.root_dir / path).resolve())


if __name__ == "__main__":
    daemon = NeuralPulsarDaemon(interval=1)
    daemon._pulse_cycle()
    logger.info("[Test] Single pulse complete.")
