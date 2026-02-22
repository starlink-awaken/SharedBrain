import re
import os
import shutil
import json
import hashlib
import sqlite3
import time
import importlib
import logging
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, Optional, List
from pathlib import Path

import yaml

# 🎯 P0-1 Fix: Proper Pathing for Standards
import sys

ROOT_DIR = Path(__file__).resolve().parents[3]
DEFAULT_SPRINT_CAP_MILLI_ECU = 100000
STANDARDS_PATH = ROOT_DIR / "04-governance" / "02-standards"
if str(STANDARDS_PATH) not in sys.path:
    sys.path.insert(0, str(STANDARDS_PATH))

# 🎯 P0-2 Fix: Import fallback managers from system_loader
try:
    core_path = Path(__file__).resolve().parent.parent / "core"
    if str(core_path) not in sys.path:
        sys.path.insert(0, str(core_path))
    from system_loader import _StubHealthManager, _StubInterruptManager
except ImportError:
    # Define inline if system_loader not available yet
    class _StubHealthManager:
        def __init__(self):
            self.db_path = None
            self.archive_dir = None

        def evaluate_system_health(self):
            """Real health check even in fallback mode - P0-4 Fix."""
            db_path = self.db_path

            if not db_path or not os.path.exists(db_path):
                return {"status": "unknown", "load": 0.5, "fallback": True}

            try:
                size_ratio = 0.0
                pending_ratio = 0.0

                # Check database size
                try:
                    db_size = os.path.getsize(db_path)
                    size_ratio = min(1.0, db_size / (100 * 1024 * 1024))
                except OSError:
                    size_ratio = 0.5

                # Check pending event ratio
                try:
                    with sqlite3.connect(db_path) as conn:
                        cursor = conn.execute("SELECT COUNT(*) FROM events")
                        total = int(cursor.fetchone()[0] or 0)

                        if total > 0:
                            cursor = conn.execute(
                                "SELECT COUNT(*) FROM events WHERE status IN ('pending', 'frozen')"
                            )
                            pending = int(cursor.fetchone()[0] or 0)
                            pending_ratio = pending / total
                except sqlite3.Error:
                    pending_ratio = 0.0

                load = min(1.0, size_ratio * 0.55 + pending_ratio * 0.45)

                # Determine status based on load thresholds
                if load >= 0.95:
                    status = "critical"
                elif load >= 0.90:
                    status = "degraded"
                elif load >= 0.70:
                    status = "warning"
                else:
                    status = "healthy"

                return {"status": status, "load": round(load, 3), "fallback": True}
            except Exception as e:
                return {"status": "error", "load": 0.5, "fallback": True}

        def get_degradation_level(self, load: float):
            if load > 0.95:
                return 3
            elif load > 0.90:
                return 2
            elif load > 0.75:
                return 1
            return 0

        def handle_emergency(self):
            logging.warning("[HealthManager Stub] Emergency handling (stub)")

    class _StubInterruptManager:
        def __init__(self, queue_path=None):
            self.queue_path = queue_path

        def check_for_preemption(self, level: int):
            """Real preemption check from interrupt queue - P0-4 Fix."""
            if not self.queue_path or not os.path.exists(self.queue_path):
                return None

            try:
                with open(self.queue_path, "r", encoding="utf-8") as f:
                    queue = json.load(f)

                pending = [i for i in queue if i.get("status") == "pending"]
                if not pending:
                    return None

                # Find highest priority pending interrupt
                highest = min(pending, key=lambda x: x.get("level", 3))
                if highest.get("level", 3) < level:
                    return highest
                return None
            except Exception:
                return None


class ActionStatus(str, Enum):
    PERMITTED = "permitted"
    BLOCKED = "blocked"
    DEGRADED = "degraded"
    PREEMPTED = "preempted"


try:
    from unified_models import ActionIntent, AuthResult, EventType
except ImportError:

    @dataclass
    class ActionIntent:
        actor: str
        operation: str
        target_path: str
        target_layer: int
        actor_layer: int
        reversible: bool = True
        priority: int = 5
        context: Dict[str, Any] = field(default_factory=dict)


class GovernanceViolation(Exception):
    def __init__(self, reason: str, rule_id: str):
        self.reason = reason
        self.rule_id = rule_id
        super().__init__(f"[GovernanceViolation] {rule_id}: {reason}")

    def to_dict(self):
        return {"error": "GovernanceViolation", "rule": self.rule_id, "message": self.reason}


ROOT_DIR = Path(__file__).resolve().parents[3]


class InSituGovernor:
    def __init__(self, root_dir: str = None):
        self.root_dir = Path(root_dir) if root_dir else ROOT_DIR

        # RFC-012: Sourcing from CONFIGURATION.md
        from pathlib import Path
        import yaml

        config_path = self.root_dir / "CONFIGURATION.md"
        config = {}
        if config_path.exists():
            with open(config_path, "r") as f:
                content = f.read()
                import re

                yaml_match = re.search(r"```yaml\s*(.*?)\s*```", content, re.DOTALL)
                if yaml_match:
                    config = yaml.safe_load(yaml_match.group(1))

        paths = config.get("paths", {})

        # Dynamic path resolution based on central config
        self.rules_path = self._resolve_path(
            paths.get("governance", "04-governance") + "/02-standards/rules/meta-rules.yaml"
        )
        self.matrix_path = self._resolve_path(
            paths.get("infrastructure", "08-infrastructure") + "/02-systems/matrix/matrix_data.json"
        )
        self.event_db_path = self._resolve_path(
            paths.get("event_log_db", "07-memory/02-state/event_log.db")
        )
        self.interrupt_queue_path = self._resolve_path("07-memory/02-state/interrupt_queue.json")
        self.audit_db_path = self._resolve_path(
            paths.get("audit_db", "07-memory/02-state/omniscient_chain.db")
        )
        self._event_log_manager = None

        self.health_manager = self._load_health_manager()
        self.interrupt_manager = self._load_interrupt_manager()

        try:
            from constraints.file_rule import FileRuleEngine
            from constraints.arch_rule import ArchitectureRuleEngine
            from constraints.model_rule import ModelRuleEngine

            self.file_rule = FileRuleEngine(str(self.root_dir))
            self.arch_rule = ArchitectureRuleEngine(str(self.root_dir))
            self.model_rule = ModelRuleEngine()
        except ImportError:
            self.file_rule = None
            self.arch_rule = None
            self.model_rule = None

    def pre_action_intercept(self, intent: ActionIntent, actor_layer: int) -> ActionStatus:

        # 1. Axiom Trace
        if not self._trace_axiom(intent):
            raise GovernanceViolation(
                f"Axiom trace failed for target '{intent.target_path}', no valid matrix lineage.",
                "rule-axiom-trace",
            )

        # 2. L0 Rule Engines (File & Architecture)
        if self.file_rule:
            if not self.file_rule.validate_access(intent.target_path, actor_layer):
                raise GovernanceViolation(
                    f"FileRule: Access denied for {intent.target_path}", "rule-file-access"
                )
            if not self.file_rule.validate_integrity(intent.target_path):
                raise GovernanceViolation(
                    f"FileRule: Integrity check failed for {intent.target_path}",
                    "rule-file-integrity",
                )

        if self.arch_rule and intent.target_layer is not None:
            actor_layer_str = f"L{actor_layer}"
            target_layer_str = f"L{intent.target_layer}"
            if not self.arch_rule.validate_dependency(actor_layer_str, target_layer_str):
                raise GovernanceViolation(
                    f"ArchRule: Illegal upward dependency from {actor_layer_str} to {target_layer_str}",
                    "rule-arch-dependency",
                )

        # 3. L0 Cryptographic Seal
        if intent.target_layer == 0:
            if not self._verify_l0_seal(intent):
                raise GovernanceViolation(
                    f"L0 Seal Integrity Check Failed for '{intent.target_path}'. Requires valid cryptographic signature in Omniscient Chain.",
                    "rule-l0-seal-broken",
                )

        rti_result = self._audit_rti(intent, actor_layer)
        rti_status = rti_result.get("status", ActionStatus.PERMITTED)
        if rti_status == ActionStatus.BLOCKED:
            raise GovernanceViolation(rti_result.get("reason", "R/T/I blocked"), "rule-rti-blocked")
        if rti_status == ActionStatus.PREEMPTED:
            return ActionStatus.PREEMPTED
        if rti_status == ActionStatus.DEGRADED:
            return ActionStatus.DEGRADED

        if not intent.reversible:
            self._validate_reversibility(intent)

        if not self._validate_layer_access(intent.target_layer, actor_layer):
            raise GovernanceViolation(
                "Cross-layer violation detected: L3 Actor cannot modify L0-L2 without INT0.",
                "rule-layer-integrity",
            )

        if intent.operation in ["write", "create"]:
            self._validate_hygiene(intent)

        precedent_status = self._check_precedent(intent)
        if precedent_status == ActionStatus.DEGRADED:
            return ActionStatus.DEGRADED

        return ActionStatus.PERMITTED

    def _verify_l0_seal(self, intent: ActionIntent) -> bool:
        """
        RFC-20260217-008: Verify cryptographic seal for L0 modifications.
        For now, this ensures that the previous state matches the last recorded hash in the audit chain.
        """
        # If audit DB doesn't exist, we assume seal is broken or not initialized
        if not os.path.exists(self.audit_db_path):
            # For initialization phase, we might allow if it's the first time,
            # but strictly speaking this should be false.
            # However, to avoid deadlock during bootstrap, we check if target exists.
            if not os.path.exists(intent.target_path):
                return True  # Initial creation allowed
            return False

        current_hash = self._compute_target_checksum(intent.target_path)

        # If file doesn't exist (creation), seal is valid (genesis)
        if current_hash == "none":
            return True

        try:
            with sqlite3.connect(self.audit_db_path) as conn:
                # Get last recorded hash for this target
                cursor = conn.execute(
                    """
                    SELECT after_hash 
                    FROM audit_chain 
                    WHERE target_path = ? 
                    ORDER BY timestamp DESC 
                    LIMIT 1
                    """,
                    (intent.target_path,),
                )
                row = cursor.fetchone()

                if not row:
                    print(f"[Governor] 🛑 L0 Unaudited File Detected: {intent.target_path}")
                    return False

                recorded_hash = row[0]
                if current_hash != recorded_hash:
                    print(
                        f"[Governor] 🛑 L0 Seal Mismatch! Disk: {current_hash[:8]}... != Chain: {recorded_hash[:8]}..."
                    )
                    return False

                return self._check_matrix_lineage(intent.target_path)
        except sqlite3.Error as e:
            print(f"[Governor] Audit DB Error during seal check: {e}")
            return False

    def _check_matrix_lineage(self, target_path: str) -> bool:
        """
        Verify that the target file is recognized by the Matrix SSOT.
        Files not in Matrix (but in L0) are considered ORPHANS and should not be sealed.
        """
        matrix_data = self._load_matrix_data()
        nodes = matrix_data.get("nodes", [])

        for node in nodes:
            if node.get("pillar") == 0:
                node_id = str(node.get("id", ""))
                if target_path.startswith(node_id):
                    return True

        if (
            target_path.startswith("02-heaven")
            or target_path.startswith("00-origin")
            or "neural-pulsar-daemon.py" in target_path
        ):
            return True

        print(f"[Governor] 🛑 L0 Lineage Check Failed: {target_path} not found in Matrix SSOT.")
        return False

    def _validate_reversibility(self, intent: ActionIntent):

        l0_rule = self._load_rule_map().get("l0-sealed", {})
        l0_pattern = l0_rule.get("path_pattern")
        if l0_pattern and re.match(str(l0_pattern), intent.target_path) and intent.priority > 0:
            raise GovernanceViolation(
                f"Irreversible action on sealed L0 path '{intent.target_path}' requires INT0.",
                "rule-l0-int0-required",
            )

        destructive_ops = {
            "delete",
            "remove",
            "drop",
            "overwrite",
            "rename",
            "move",
        }
        if intent.operation.lower() in destructive_ops and intent.priority > 1:
            raise GovernanceViolation(
                f"Irreversible action '{intent.operation}' on '{intent.target_path}' blocked for low priority (priority={intent.priority}, requires <=1).",
                "rule-reversibility-protection",
            )

        backup_id = self._create_backup(intent)

        if backup_id:
            print(f"[Governor] ✅ Backup created: {backup_id}")
            print(f"[Governor] Irreversible action PERMITTED for high priority: {intent.id}")
        else:
            raise GovernanceViolation(
                f"Failed to create backup for irreversible action '{intent.operation}' on '{intent.target_path}'.",
                "rule-backup-creation-failed",
            )

    def _validate_layer_access(self, target_layer: int, actor_layer: int) -> bool:
        if target_layer > actor_layer:
            return False
        return True

    def _validate_hygiene(self, intent: ActionIntent):
        # 2.1 Naming: kebab-case
        filename = os.path.basename(intent.target_path)
        if filename and not filename.startswith(".") and not filename.startswith("@"):
            # Allow UPPER_CASE for core system files at root
            is_root_system_file = (
                "/" not in intent.target_path
                and filename.endswith(".md")
                and filename.replace(".md", "").isupper()
            )
            if not is_root_system_file and not re.match(r"^[a-z0-9-]+(\.[a-z0-9]+)?$", filename):
                raise GovernanceViolation(
                    f"Naming violation: '{filename}' must be kebab-case (lowercase and hyphens).",
                    "rule-naming-convention",
                )

        # 2.2 Location: Pillar Alignment
        path_parts = intent.target_path.split("/")
        if len(path_parts) > 1:
            # Prohibit redundant index files
            if filename.lower() in ["agents.md", "index.md", "readme.md"]:
                if len(path_parts) > 2:
                    raise GovernanceViolation(
                        f"Redundant index file: '{intent.target_path}' is prohibited in deep directories.",
                        "rule-no-redundant-index",
                    )

    def _validate_frontmatter(self, content: str, path: str):
        if not path.endswith(".md"):
            return
        if not content.startswith("---"):
            raise GovernanceViolation(
                f"Metadata violation: '{path}' is missing YAML frontmatter.",
                "rule-metadata-required",
            )

        required_fields = ["Status:", "Version:", "Owner:", "Created:", "Layer:", "Type:"]
        for field in required_fields:
            if field not in content:
                raise GovernanceViolation(
                    f"Metadata violation: '{path}' is missing required field '{field}'.",
                    "rule-metadata-incomplete",
                )

    def _trace_axiom(self, intent: ActionIntent) -> bool:
        # 🎯 P0-Audit: Add bootstrap bypass for root config files to prevent deadlock
        bootstrap_targets = [
            "neural-pulsar-daemon.py",
            "CONFIGURATION.md",
            "meta-rules.yaml",
            "event_log.db",  # Explicitly allow event log sync during bootstrap/heavy load
        ]
        if any(t in intent.target_path for t in bootstrap_targets):
            return True

        matrix_data = self._load_matrix_data()
        target_nodes = self._map_target_nodes(intent.target_path, matrix_data)
        if not target_nodes:
            return False

        node_map = {
            str(node.get("id", "")): node for node in matrix_data.get("nodes", []) if node.get("id")
        }
        adjacency = {node_id: set() for node_id in node_map}
        for relation in matrix_data.get("relations", []):
            source = relation.get("source")
            target = relation.get("target")
            if source in adjacency and target in adjacency:
                adjacency[source].add(target)
                adjacency[target].add(source)

        origin_nodes = set()
        for node_id, node in node_map.items():
            pillar = node.get("pillar")
            name = str(node.get("name", "")).lower()
            if (
                pillar == 0
                or node_id.startswith("00-")
                or "origin" in node_id.lower()
                or "origin" in name
            ):
                origin_nodes.add(node_id)

        if origin_nodes:
            for target_id in target_nodes:
                if self._has_graph_path(target_id, origin_nodes, adjacency):
                    return True

        for target_id in target_nodes:
            node = node_map.get(target_id, {})
            status = str(node.get("status", "")).upper()
            degree = len(adjacency.get(target_id, set()))
            if status == "ACTIVE" and degree >= 1:
                return True
        return False

    def _audit_rti(self, intent: ActionIntent, actor_layer: int) -> Dict[str, Any]:
        rules = self._load_rule_map()

        level_pattern = (
            rules.get("rule-i-priority", {}).get("condition", {}).get("pattern", r"^INT[0-3]$")
        )

        queue_levels = self._pending_interrupt_levels()
        for level in queue_levels:
            token = f"INT{level}"
            if not re.match(str(level_pattern), token):
                return {
                    "status": ActionStatus.BLOCKED,
                    "reason": f"Invalid interrupt level token '{token}' violates Rule-I.",
                }

        if self.interrupt_manager:
            # Ensure we call the method on an instance
            preemption = self.interrupt_manager.check_for_preemption(3)
            if preemption:
                level = int(preemption.get("level", 3))
                if level <= 1:
                    return {
                        "status": ActionStatus.PREEMPTED,
                        "reason": f"Rule-I preemption by INT{level} from {preemption.get('source', 'unknown')}",
                    }
                if level == 2:
                    return {
                        "status": ActionStatus.DEGRADED,
                        "reason": "Rule-I detected INT2, entering degraded mode",
                    }

        # --- Rule-S: ECU Spend Circuit Breaker ---
        rule_s = rules.get("Rule-S", {})
        raw_rule_s_threshold = rule_s.get("threshold", 0.90)
        try:
            spend_threshold = float(raw_rule_s_threshold)
        except (TypeError, ValueError):
            spend_threshold = 0.90

        sprint_id = os.environ.get("SHAREDBRAIN_SPRINT_ID", "sprint-0")
        spend_ratio = self._compute_spend_ratio(sprint_id)
        if spend_ratio >= spend_threshold:
            self._inject_circuit_breaker_int1()
            soft_mode = os.environ.get("SHAREDBRAIN_SOFT_MODE", "0") == "1"
            if soft_mode:
                return {
                    "status": ActionStatus.PERMITTED,
                    "reason": f"Rule-S: SOFT_MODE — ECU spend ratio {spend_ratio:.2%} >= {spend_threshold:.0%} threshold (logged, not blocked)",
                }
            return {
                "status": ActionStatus.BLOCKED,
                "reason": f"Rule-S: ECU spend ratio {spend_ratio:.2%} >= {spend_threshold:.0%} threshold",
            }

        threshold = rules.get("rule-r-context", {}).get("condition", {}).get("threshold", 0.90)
        try:
            threshold = float(threshold)
        except (TypeError, ValueError):
            threshold = 0.90

        current_load = self._estimate_context_load()
        if current_load >= 0.95:
            if self.health_manager:
                self.health_manager.handle_emergency()
            return {
                "status": ActionStatus.BLOCKED,
                "reason": f"Rule-R critical load ({current_load:.2f})",
            }
        if current_load >= threshold:
            return {
                "status": ActionStatus.DEGRADED,
                "reason": f"Rule-R threshold exceeded ({current_load:.2f} >= {threshold:.2f})",
            }

        delay_limit = float(getattr(intent, "timeout_seconds", 60.0) or 60.0)
        requested_at = getattr(intent, "requested_at", None)
        if isinstance(requested_at, (int, float)):
            delay = time.time() - float(requested_at)
            if delay > delay_limit:
                return {
                    "status": ActionStatus.DEGRADED,
                    "reason": f"Rule-T delay exceeded ({delay:.1f}s > {delay_limit:.1f}s)",
                }

        return {"status": ActionStatus.PERMITTED, "reason": "Rule-R/T/I passed"}

    def _check_precedent(self, intent: ActionIntent) -> ActionStatus:
        recent = self._read_recent_precedents(intent)
        if not recent:
            return ActionStatus.PERMITTED

        risky_statuses = {"blocked", "rejected", "error", "failed", "degraded"}
        risky = [item for item in recent if str(item.get("status", "")).lower() in risky_statuses]
        ratio = len(risky) / len(recent)

        if len(risky) >= 3 and ratio >= 0.5:
            print(
                f"[Governor] ⚠️ Precedent risk: {len(risky)}/{len(recent)} recent similar actions were unstable"
            )
            return ActionStatus.DEGRADED
        return ActionStatus.PERMITTED

    def _read_recent_precedents(self, intent: ActionIntent) -> List[Dict[str, Any]]:
        records: List[Dict[str, Any]] = []

        target_prefix = intent.target_path.split("/", 1)[0]
        op = intent.operation

        # Escape LIKE special characters to prevent wildcard injection
        escaped_prefix = target_prefix.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")

        if os.path.exists(self.audit_db_path):
            try:
                with sqlite3.connect(self.audit_db_path) as conn:
                    cursor = conn.execute(
                        """
                        SELECT timestamp, status, reason
                        FROM audit_chain
                        WHERE intent = ? AND target_path LIKE ? ESCAPE '\\'
                        ORDER BY timestamp DESC
                        LIMIT 30
                        """,
                        (op, f"{escaped_prefix}%"),
                    )
                    for ts, status, reason in cursor.fetchall():
                        records.append({"timestamp": ts, "status": status, "reason": reason})
            except sqlite3.Error:
                pass

        if os.path.exists(self.event_db_path):
            try:
                with sqlite3.connect(self.event_db_path) as conn:
                    cursor = conn.execute(
                        "SELECT timestamp, type, payload, status FROM events ORDER BY timestamp DESC LIMIT 80"
                    )
                    for ts, event_type, payload_raw, status in cursor.fetchall():
                        payload = {}
                        try:
                            payload = json.loads(payload_raw) if payload_raw else {}
                        except json.JSONDecodeError:
                            payload = {}

                        payload_path = str(payload.get("target_path", ""))
                        payload_op = str(payload.get("operation", event_type or ""))
                        if payload_op == op and payload_path.startswith(target_prefix):
                            records.append(
                                {
                                    "timestamp": ts,
                                    "status": status,
                                    "reason": payload.get("reason", ""),
                                }
                            )
            except sqlite3.Error:
                pass

        records.sort(key=lambda item: float(item.get("timestamp") or 0), reverse=True)
        return records[:30]

    def _load_matrix_data(self) -> Dict[str, Any]:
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

    def _load_rule_map(self) -> Dict[str, Dict[str, Any]]:
        if not os.path.exists(self.rules_path):
            return {}
        try:
            with open(self.rules_path, "r", encoding="utf-8") as f:
                raw = yaml.safe_load(f) or {}
        except Exception:
            return {}

        mapping: Dict[str, Dict[str, Any]] = {}
        for rule in raw.get("rules", []):
            rule_id = str(rule.get("id", "")).strip()
            if rule_id:
                mapping[rule_id] = rule
        return mapping

    def _map_target_nodes(self, target_path: str, matrix_data: Dict[str, Any]) -> List[str]:
        nodes = matrix_data.get("nodes", [])
        if not target_path or not isinstance(nodes, list):
            return []

        first = target_path.split("/", 1)[0]
        pillar = int(first[:2]) if len(first) >= 2 and first[:2].isdigit() else None

        matched: List[str] = []
        lower_first = first.lower()
        lower_path = target_path.lower()

        for node in nodes:
            node_id = str(node.get("id", ""))
            node_name = str(node.get("name", ""))
            node_pillar = node.get("pillar")

            if pillar is not None and isinstance(node_pillar, int) and node_pillar == pillar:
                matched.append(node_id)
                continue
            if lower_first and lower_first in node_id.lower():
                matched.append(node_id)
                continue
            if lower_path in node_name.lower():
                matched.append(node_id)

        return [node_id for node_id in dict.fromkeys(matched) if node_id]

    def _has_graph_path(
        self,
        start: str,
        targets: set,
        adjacency: Dict[str, set],
    ) -> bool:
        if start in targets:
            return True
        visited = set()
        queue = [start]
        while queue:
            current = queue.pop(0)
            if current in visited:
                continue
            visited.add(current)
            for nxt in adjacency.get(current, set()):
                if nxt in targets:
                    return True
                if nxt not in visited:
                    queue.append(nxt)
        return False

    def _pending_interrupt_levels(self) -> List[int]:
        queue_path = self.interrupt_queue_path
        if not os.path.exists(queue_path):
            return []
        try:
            with open(queue_path, "r", encoding="utf-8") as f:
                queue = json.load(f)
            levels: List[int] = []
            for item in queue:
                if item.get("status") != "pending":
                    continue
                level = item.get("level")
                if isinstance(level, int):
                    levels.append(level)
            return levels
        except Exception:
            return []

    def _compute_spend_ratio(self, sprint_id: str) -> float:
        try:
            if self._event_log_manager is None:
                try:
                    from memory.event_log import EventLogManager
                except ImportError:
                    memory_path = Path(__file__).resolve().parent.parent / "memory"
                    if str(memory_path) not in sys.path:
                        sys.path.insert(0, str(memory_path))
                    from event_log import EventLogManager

                self._event_log_manager = EventLogManager(db_path=self.event_db_path)

            total_spend = int(self._event_log_manager.get_total_spend(sprint_id))
        except Exception:
            return 0.0

        sprint_cap_raw = os.environ.get(
            "SHAREDBRAIN_SPRINT_CAP_MILLI_ECU", str(DEFAULT_SPRINT_CAP_MILLI_ECU)
        )
        try:
            sprint_cap = int(sprint_cap_raw)
        except (TypeError, ValueError):
            sprint_cap = DEFAULT_SPRINT_CAP_MILLI_ECU

        if sprint_cap == 0:
            return 1.0

        return total_spend / float(sprint_cap)

    def _inject_circuit_breaker_int1(self):
        queue_path = Path(self.interrupt_queue_path)
        queue_path.parent.mkdir(parents=True, exist_ok=True)

        queue: List[Dict[str, Any]] = []
        if queue_path.exists():
            try:
                with open(queue_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, list):
                    queue = loaded
            except Exception:
                queue = []

        exists = any(
            item.get("level") == 1 and item.get("source") == "CircuitBreaker"
            for item in queue
            if isinstance(item, dict)
        )
        if exists:
            return

        queue.append(
            {
                "level": 1,
                "source": "CircuitBreaker",
                "reason": "TotalSpend/SprintCap >= 0.90",
                "timestamp": datetime.now().isoformat(),
                "status": "pending",
            }
        )

        with open(queue_path, "w", encoding="utf-8") as f:
            json.dump(queue, f, ensure_ascii=False, indent=2)

    def _estimate_context_load(self) -> float:
        if not self.health_manager:
            return 0.0

        db_path = getattr(self.health_manager, "db_path", self.event_db_path)
        size_ratio = 0.0
        pending_ratio = 0.0

        if os.path.exists(db_path):
            try:
                size_ratio = min(1.0, os.path.getsize(db_path) / (100 * 1024 * 1024))
            except OSError:
                size_ratio = 0.0

            try:
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.execute("SELECT COUNT(*) FROM events")
                    total = int(cursor.fetchone()[0] or 0)
                    if total > 0:
                        cursor = conn.execute(
                            "SELECT COUNT(*) FROM events WHERE status IN ('pending', 'frozen')"
                        )
                        pending = int(cursor.fetchone()[0] or 0)
                        pending_ratio = pending / total
            except sqlite3.Error:
                pending_ratio = 0.0

        return min(1.0, size_ratio * 0.55 + pending_ratio * 0.45)

    def _load_health_manager(self):
        try:
            # Try loading via SystemLoader first if available
            try:
                from system_loader import SystemLoader, ModuleLoaders

                return ModuleLoaders.load_health_manager()
            except ImportError:
                pass

            # Fallback to direct import (handling hyphen)
            try:
                module = importlib.import_module("health_manager")
            except ImportError:
                module = importlib.import_module("health-manager")

            manager = module.SystemHealthManager()
            manager.db_path = self.event_db_path
            manager.archive_dir = self._resolve_path("07-memory/12-archive")
            os.makedirs(manager.archive_dir, exist_ok=True)
            return manager
        except Exception as e:
            # 🎯 P0-2 Fix: Return fallback instead of None
            logging.warning(f"[Governor] Health manager load failed: {e}, using fallback")
            manager = _StubHealthManager()
            manager.db_path = self.event_db_path
            manager.archive_dir = self._resolve_path("07-memory/12-archive")
            return manager

    def _load_interrupt_manager(self):
        try:
            from system_loader import SystemLoader, ModuleLoaders

            manager = ModuleLoaders.load_interrupt_manager()
            # If it returned a class, instantiate it
            if isinstance(manager, type):
                queue_path = self._resolve_path("07-memory/02-state/interrupt_queue.json")
                return manager(queue_path=queue_path)
            return manager
        except Exception as e:
            logging.warning(f"[Governor] Interrupt manager load failed: {e}, using fallback")
            queue_path = self._resolve_path("07-memory/02-state/interrupt_queue.json")
            return _StubInterruptManager(queue_path=queue_path)

    def _resolve_path(self, path_value: str) -> str:
        path = Path(path_value)
        if path.is_absolute():
            return str(path)
        return str((self.root_dir / path).resolve())

    def _create_backup(self, intent: ActionIntent) -> Optional[str]:
        """Create versioned backup of target before irreversible action."""
        try:
            backup_dir = Path("07-memory/02-state/backups")
            backup_dir.mkdir(parents=True, exist_ok=True)

            target_path = Path(intent.target_path)

            if not target_path.exists():
                print(f"[Governor] Target does not exist yet: {intent.target_path}")
                return self._create_backup_manifest(intent, backup_dir, None)

            if target_path.is_file():
                return self._backup_file(intent, target_path, backup_dir)
            elif target_path.is_dir():
                return self._backup_directory(intent, target_path, backup_dir)
            else:
                return None

        except Exception as e:
            print(f"[Governor] Backup creation failed: {e}")
            return None

    def _backup_file(
        self, intent: ActionIntent, target_path: Path, backup_dir: Path
    ) -> Optional[str]:
        """Backup a single file with versioning."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_id = (
                f"backup_{timestamp}_{hashlib.md5(str(target_path).encode()).hexdigest()[:8]}"
            )

            backup_item_dir = backup_dir / backup_id
            backup_item_dir.mkdir(parents=True, exist_ok=True)

            backup_file = backup_item_dir / target_path.name
            shutil.copy2(target_path, backup_file)

            return self._create_backup_manifest(intent, backup_dir, backup_id)

        except Exception as e:
            print(f"[Governor] File backup failed: {e}")
            return None

    def _backup_directory(
        self, intent: ActionIntent, target_path: Path, backup_dir: Path
    ) -> Optional[str]:
        """Backup an entire directory with versioning."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_id = (
                f"backup_{timestamp}_{hashlib.md5(str(target_path).encode()).hexdigest()[:8]}"
            )

            backup_item_dir = backup_dir / backup_id
            backup_item_dir.mkdir(parents=True, exist_ok=True)

            backup_dest = backup_item_dir / target_path.name
            shutil.copytree(target_path, backup_dest, dirs_exist_ok=True)

            return self._create_backup_manifest(intent, backup_dir, backup_id)

        except Exception as e:
            print(f"[Governor] Directory backup failed: {e}")
            return None

    def _create_backup_manifest(
        self, intent: ActionIntent, backup_dir: Path, backup_id: Optional[str]
    ) -> Optional[str]:
        """Create manifest entry for backup with metadata."""
        try:
            manifest_path = backup_dir / "manifest.json"

            manifest = {}
            if manifest_path.exists():
                with open(manifest_path, "r") as f:
                    manifest = json.load(f)

            if not backup_id:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_id = f"backup_{timestamp}_nofile"

            manifest[backup_id] = {
                "id": backup_id,
                "timestamp": datetime.now().isoformat(),
                "actor": intent.actor,
                "action": intent.operation,
                "target_path": intent.target_path,
                "intent_id": intent.id,
                "priority": intent.priority,
                "checksum": self._compute_target_checksum(intent.target_path),
            }

            with open(manifest_path, "w") as f:
                json.dump(manifest, f, indent=2)

            return backup_id

        except Exception as e:
            print(f"[Governor] Manifest creation failed: {e}")
            return None

    def _compute_target_checksum(self, target_path: str) -> str:
        """Compute SHA-256 checksum of target for integrity verification."""
        try:
            path = Path(target_path)

            if not path.exists():
                return "none"

            if path.is_file():
                sha256 = hashlib.sha256()
                with open(path, "rb") as f:
                    for chunk in iter(lambda: f.read(4096), b""):
                        sha256.update(chunk)
                return sha256.hexdigest()
            else:
                return "directory"

        except Exception:
            return "error"
