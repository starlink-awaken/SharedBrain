import importlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

# 🎯 Trigger SystemLoader Auto-Pathing FIRST
ROOT_DIR = Path(__file__).resolve().parents[3]
CORE_PATH = ROOT_DIR / "08-infrastructure/02-systems/core"
if str(CORE_PATH) not in sys.path:
    sys.path.insert(0, str(CORE_PATH))

try:
    from system_loader import ModuleLoaders, SystemLoader
except ImportError:
    # Manual fallback for path resolution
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
    def notify(self, payload: dict[str, Any]):
        print(f"[Pulsar] Notification: {payload.get('msg', '')}")


class _NoopSuggestion:
    def check_for_stagnation(self):
        return None


import importlib.util


class NeuralPulsarDaemon:
    def __init__(self, interval: int = 300):
        self.interval = interval
        self.is_running = False
        self.root_dir = ROOT_DIR

        # Load core governance and memory managers via unified loaders
        InSituGovernorClass = ModuleLoaders.load_governor()
        self.governor = InSituGovernorClass() if InSituGovernorClass else None

        self.log_manager = ModuleLoaders.load_event_log()()
        self.health_manager = ModuleLoaders.load_health_manager()()
        self.interrupt_manager = ModuleLoaders.load_interrupt_manager()()

        self.event_db_path = self._resolve_path("07-memory/02-state/event_log.db")
        self.health_manager.db_path = self.event_db_path
        self.health_manager.archive_dir = self._resolve_path("07-memory/12-archive")
        os.makedirs(self.health_manager.archive_dir, exist_ok=True)

        # Handle InterruptManager instantiation
        try:
            from interrupt_manager import InterruptManager

            self.interrupt_manager = InterruptManager(
                queue_path=self._resolve_path("07-memory/02-state/interrupt_queue.json")
            )
        except ImportError:
            # Fallback if manual import fails
            pass

        self.running = False
        self.pulse_counter = 0  # 🔧 FIX P0-1: Track pulse cycles as integer
        self.matrix_path = self._resolve_path(
            "08-infrastructure/02-systems/matrix/matrix_data.json"
        )
        self.bulletin_path = self._resolve_path("08-infrastructure/01-hive/Bulletin.md")
        self.last_cycle_started: float | None = None

        self._load_subsystems()

        # RFC-010: Initialize Hologram Bridge and Consensus Engine
        try:
            sys.path.append(str(ROOT_DIR / "08-infrastructure/03-core/Observability"))
            from hologram_bridge import hologram_bridge

            self.hologram = hologram_bridge
            ConsensusEngineClass = ModuleLoaders.load_consensus_engine()
            self.consensus = ConsensusEngineClass()  # Council module
        except Exception as e:
            print(f"[Pulsar] RFC-010 components failed to load: {e}")
            self.hologram = None
            self.consensus = None

        # Initialize missing attribute fallbacks (used in pulse_cycle)
        self.memory = self.log_manager  # Line 160: memory for append_event
        self.argus = _NoopArgus()  # Line 235: argus for scan_external_world
        self.context_eng = _NoopContextEngineer()  # Line 314: context_eng for record_feedback
        self.dreamer = _NoopDreaming()  # Line 371: dreamer for enter_dream_state
        self.suggester = _NoopSuggestion()  # Line 373: suggester for check_for_stagnation
        self.notifier = _NoopNotifier()  # Line 218, 377: notifier for notify
        self.intent_predictor = _NoopPredictor()  # intent_predictor for predict_next_intent
        self.processor = None  # Line 311: processor for process_pending

    def _load_subsystems(self):
        """Dynamically load Epoch 3 subsystems to avoid hard dependencies."""
        self.debate_manager = self._load_module(
            "debate_manager", "05-actors/05-council/debate-manager.py", "DebateManager"
        )
        self.consolidator = self._load_module(
            "consolidator",
            "08-infrastructure/02-systems/memory/consolidator.py",
            "MemoryConsolidator",
        )

    def _load_module(self, name, path, class_name):
        try:
            full_path = Path(self.root_dir) / path
            if not full_path.exists():
                return None
            spec = importlib.util.spec_from_file_location(name, full_path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return getattr(mod, class_name)()
        except Exception as e:
            print(f"[Pulsar] Failed to load {name}: {e}")
            return None

    def start(self):
        print(f"[Pulsar] Starting Neural Pulsar Daemon (Interval: {self.interval}s)...")
        self.running = True
        while self.running:
            try:
                self._pulse_cycle()
            except KeyboardInterrupt:
                self.stop()
            except Exception as e:
                print(f"[Pulsar] Cycle Error: {e}")

            time.sleep(self.interval)

    def stop(self):
        print("[Pulsar] Stopping Daemon...")
        self.running = False

    def _pulse_cycle(self):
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
        print(f"\n--- Pulse Cycle {cycle_id} (counter={self.pulse_counter}) ---")

        drift_seconds = 0.0
        if self.last_cycle_started is not None:
            expected_next = self.last_cycle_started + self.interval
            drift_seconds = max(0.0, cycle_started - expected_next)
            if drift_seconds > 30:
                # Handle InterruptLevel if not imported
                try:
                    from interrupt_manager import InterruptLevel

                    level = InterruptLevel.INT1
                except ImportError:
                    level = 1

                self.interrupt_manager.raise_interrupt(
                    level,
                    "NeuralPulsarDaemon",
                    {
                        "msg": "Rule-T drift exceeded 30 seconds, calibration required",
                        "drift_seconds": round(drift_seconds, 2),
                    },
                )
        self.last_cycle_started = cycle_started

        print("[P1] Sensing environment...")
        sensed_state = self._sense_environment(drift_seconds)
        self.memory.append_event("system_sense", sensed_state)

        # RFC-010: Stream state to Hologram
        if self.hologram:
            import asyncio

            try:
                # Basic non-blocking bridge update
                asyncio.run(self.hologram.stream_state(sensed_state.get("matrix", {}), "ACTIVE"))
            except Exception as e:
                print(f"[P1] Hologram stream failed: {e}")

        preemption = self.interrupt_manager.check_for_preemption(3)
        if preemption and int(preemption.get("level", 3)) <= 1:
            print(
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
            print("[P1] Rule-R RC3 detected, triggering emergency compact")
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
            if hasattr(self.intent_predictor, "predict_next_intent"):
                prediction = self.intent_predictor.predict_next_intent()
            elif hasattr(self.intent_predictor, "predict_evolution_intent"):
                prediction_data = self.intent_predictor.predict_evolution_intent()
                from collections import namedtuple

                Prediction = namedtuple(
                    "Prediction", ["command", "confidence", "source", "trajectory"]
                )
                prediction = Prediction(
                    command=prediction_data.get("intent", "stabilize"),
                    confidence=1.0 if prediction_data.get("intent") != "debug" else 0.0,
                    source="IntentPredictor",
                    trajectory=[prediction_data.get("target", "system")],
                )
        except Exception as e:
            print(f"[P1] Intent prediction failed: {e}")

        if prediction:
            print(
                f"[P1] Intent Predicted: '{prediction.command}' (confidence: {prediction.confidence:.2f})"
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
            print("[P2] Pulse preempted by Rule-I")
            self.memory.append_event(
                "pulse_preempted", {"cycle_id": cycle_id, "source": "governor"}
            )
            return
        if status == ActionStatus.BLOCKED:
            print("[P2] Pulse blocked by governor")
            self.memory.append_event("pulse_blocked", {"cycle_id": cycle_id})
            return
        degraded_mode = degradation_level >= 2 or status == ActionStatus.DEGRADED

        print("[P3] Executing memory sync...")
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

        print("[P4] Evaluating context efficiency...")
        self.context_eng.record_feedback(
            "default_task",
            not degraded_mode,
            f"Pulse context_load={context_load:.2f}, drift={drift_seconds:.2f}",
        )

        print("[P4] Running system hygiene audit...")
        try:
            subprocess.run(
                ["python3", self._resolve_path("10-support/01-scripts/hygiene-check.py")],
                check=False,
                capture_output=True,
            )
        except Exception as e:
            print(f"[Pulsar] Hygiene audit failed: {e}")

        # RFC-010: Trigger Active Hunting (Red-Blue Team Simulation)
        try:
            from probes.security_probe import SecurityProbe

            print("[P4] 🛡️ Active Hunting engaged: Stressing Governor...")
            probe = SecurityProbe(self.governor)
            # Simulate a bypass attempt to verify ProxyTrap/Governor
            result = probe.run_attack_vector("BYPASS_ILS_DIRECT_OPEN")
            print(f"[P4] 🛡️ Probe Result: {result}")
            self.memory.append_event(
                "security_probe", {"result": result, "vector": "BYPASS_ILS_DIRECT_OPEN"}
            )
        except Exception as e:
            print(f"[P4] Active Hunting skipped/failed: {e}")

        if (
            self.pulse_counter % 5 == 0
        ):  # 🔧 FIX P0-1: Use pulse_counter instead of cycle_id (string)
            print("[P4] Running Task Scanner (RFC-009)...")
            try:
                subprocess.run(
                    ["python3", self._resolve_path("10-support/01-scripts/task-scanner.py")],
                    check=False,
                    capture_output=True,
                    timeout=30,  # 🔧 Prevent zombie processes
                )
            except Exception as e:
                print(f"[Pulsar] Task Scanner failed: {e}")

        # Epoch 3: Memory Consolidation
        if self.consolidator:
            print("[P4] Consolidating memory...")
            try:
                self.consolidator.consolidate_daily()
            except Exception as e:
                print(f"[Pulsar] Consolidation failed: {e}")

        print("[P5] Evolution engine...")
        self._evolve_system(sensed_state, external_findings, prediction)

        if not degraded_mode:
            self.dreamer.enter_dream_state()

        self.suggester.check_for_stagnation()

        # [P6] Cognitive Persistence (Auto Mind-Sync)
        self._persist_thoughts()

        # RFC-010: Metabolic Welfare
        if hasattr(self, "welfare") and self.welfare:
            # Simple heuristic: Daily grant on first pulse of the hour or similar
            # For MVP: Run every 10 pulses (~50 mins) to demonstrate
            if self.pulse_counter % 10 == 0:
                print("[P6] Processing metabolic welfare grants...")
                self.welfare.process_daily_grants()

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

    def _persist_thoughts(self):
        """RFC-009: Automated logic snapshotting during pulsar cycle."""
        buffer_path = Path(self._resolve_path("07-memory/02-state/thought_buffer.json"))
        if not buffer_path.exists():
            return

        try:
            with open(buffer_path, encoding="utf-8") as f:
                thoughts = json.load(f)

            if not thoughts:
                return

            # Group thoughts by active intent (heuristic: latest intent in log)
            events = self.memory.read_all_events()
            latest_intent_id = "unknown"
            for ev in reversed(events):
                if ev.get("type") in ["user_command", "intent_prediction"]:
                    latest_intent_id = ev.get("id", "unknown")
                    break

            snapshot_dir = Path(self._resolve_path("07-memory/08-dialectic"))
            snapshot_dir.mkdir(parents=True, exist_ok=True)
            target = snapshot_dir / f"mind-snapshot-auto-{latest_intent_id[:8]}.json"

            snapshot = {
                "task_id": f"auto-{latest_intent_id[:8]}",
                "timestamp": datetime.now().isoformat(),
                "actor": "@Pulsar-Auto",
                "mind_map": {
                    "thoughts": thoughts,
                    "event_summary": [f"{ev['type']}: {ev['status']}" for ev in events[-10:]]
                }
            }

            with open(target, "w", encoding="utf-8") as f:
                json.dump(snapshot, f, indent=2, ensure_ascii=False)

            # Clear buffer
            with open(buffer_path, "w", encoding="utf-8") as f:
                json.dump([], f)

            print(f"[P6] Logic snapshot auto-persisted: {target.name}")
        except Exception as e:
            print(f"[P6] Auto-persist failed: {e}")

    def _sense_environment(self, drift_seconds: float) -> dict[str, Any]:
        event_stats = self._event_stats()
        matrix_summary = self._matrix_summary()
        bulletin_ts = self._read_bulletin_timestamp()
        load_avg = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0

        context_load = self._compute_context_load(event_stats, matrix_summary)
        
        # RFC-009: Auditor Sync
        auditor_report = {}
        if hasattr(self, "v5_auditor") and self.v5_auditor:
            auditor_report = self.v5_auditor.get_health_report()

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
            "auditor": auditor_report
        }

    def _event_stats(self) -> dict[str, Any]:
        events = self.memory.read_all_events()
        total = len(events)
        pending = sum(1 for ev in events if ev.get("status") in {"pending", "frozen"})
        synced = sum(1 for ev in events if ev.get("status") == "synced")

        event_types: dict[str, int] = {}
        timestamps: list[float] = []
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

    def _matrix_summary(self) -> dict[str, Any]:
        matrix = self._load_matrix()
        nodes = matrix.get("nodes", []) if isinstance(matrix, dict) else []
        relations = matrix.get("relations", []) if isinstance(matrix, dict) else []

        low_nodes: list[dict[str, Any]] = []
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
        self, event_stats: dict[str, Any], matrix_summary: dict[str, Any]
    ) -> float:
        total_events = max(int(event_stats.get("total_events", 0)), 1)
        pending_events = int(event_stats.get("pending_events", 0))
        pending_ratio = pending_events / total_events

        db_size_ratio = min(1.0, int(event_stats.get("db_size_bytes", 0)) / (100 * 1024 * 1024))

        total_nodes = max(int(matrix_summary.get("total_nodes", 0)), 1)
        low_ratio = int(matrix_summary.get("low_maturity_count", 0)) / total_nodes

        return min(1.0, pending_ratio * 0.45 + db_size_ratio * 0.35 + low_ratio * 0.20)

    def _read_bulletin_timestamp(self) -> float:
        if not os.path.exists(self.bulletin_path):
            return 0.0

        try:
            with open(self.bulletin_path, encoding="utf-8") as f:
                lines = f.readlines()
            for line in reversed(lines):
                m = re.search(r"\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\]", line)
                if m:
                    return time.mktime(time.strptime(m.group(1), "%Y-%m-%d %H:%M:%S"))
        except Exception:
            return 0.0
        return 0.0

    def _evolve_system(
        self,
        sensed_state: dict[str, Any],
        external_findings: list[dict[str, Any]],
        prediction: Any | None,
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
            print(f"[P5] Evolution: {json.dumps(metrics, ensure_ascii=False)}")
        except Exception as e:
            print(f"[P5] Evolution failed: {e}")

    def _compute_metrics(
        self,
        sensed_state: dict[str, Any],
        external_findings: list[dict[str, Any]],
        prediction: Any | None,
    ) -> dict[str, Any]:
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

    def _update_matrix(self, metrics: dict[str, Any]) -> None:
        matrix = self._load_matrix()
        if not matrix:
            matrix = {"nodes": [], "relations": []}

        nodes = matrix.get("nodes", [])
        relations = matrix.get("relations", [])

        degree_map: dict[str, int] = {}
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
        print(f"[P5] Matrix updated (infra maturity: {avg_maturity}/100)")

    def _load_matrix(self) -> dict[str, Any]:
        if not os.path.exists(self.matrix_path):
            return {"nodes": [], "relations": []}
        try:
            with open(self.matrix_path, encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                return data
        except Exception:
            return {"nodes": [], "relations": []}
        return {"nodes": [], "relations": []}

    def _node_maturity(self, node: dict[str, Any], relations: list[dict[str, Any]]) -> int:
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
    # 5-minute (300 seconds) autonomous heartbeat interval
    daemon = NeuralPulsarDaemon(interval=300)
    daemon.start()
