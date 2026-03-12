"""
---
Type: Core Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: "[!!] RULE_INTERCEPTION_AND_SECURITY_SHIELD"
Summary: 'SovereignShield — The security shield and rule interceptor of the microkernel'
Tags:
- security
- shield
- interception
- rules
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Sovereign Shield ≡ Module
# 内涵 ≝ {Sovereign, Shield}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SovereignShield)}
# 功能 ⊢ {Sovereign_Shield, Init_Sovereign, Validate_Shield}
# =============================================================================
# 🛡️ SovereignShield - The security shield and rule interceptor
# Purpose: Intercept operations and enforce security policies
import functools
import importlib.util
import json
import logging
import os
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

from nucleus.interfaces import IOrgan

_log = logging.getLogger(__name__)
if "BOS_ROOT" in os.environ:
    _bos_root = os.environ.get("BOS_ROOT", "")
    if _bos_root:
        sys.path.insert(0, _bos_root)
else:
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../")))

import logging

_log = logging.getLogger(__name__)



def _load_gateway_class():
    root = os.environ.get("BOS_ROOT", os.getcwd())
    gateway_path = Path(root) / "nucleus" / "Z-Microkernel" / "gateways" / "cognitive_gateway.py"
    spec = importlib.util.spec_from_file_location("_bos_cognitive_gateway", str(gateway_path))
    if spec is None or spec.loader is None:
        raise ImportError("failed_to_load_cognitive_gateway")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not hasattr(module, "Gateway"):
        raise ImportError("cognitive_gateway_missing_Gateway")
    return module.Gateway


Gateway = _load_gateway_class()


class RuleInterceptor:
    def __init__(self, root_dir=None):
        self.root = Path(root_dir or os.environ.get("BOS_ROOT", os.getcwd()))
        self.matrix_path = self.root / "nucleus/Z-Microkernel/data/rule_matrix.json"
        self.rules = self._load_matrix()

    def _load_matrix(self):
        if self.matrix_path.exists():
            try:
                with open(self.matrix_path, encoding="utf-8") as f:
                    data = json.load(f)
                    return data.get("rules", [])
            except Exception:
                return []
        return []

    def _match_rules_for_action(self, action_name: str, context: dict):
        matched = []
        action_lower = action_name.lower()
        for rule in self.rules:
            if (
                action_lower in rule.get("id", "").lower()
                or action_lower in rule.get("class", "").lower()
            ):
                matched.append(rule)
            elif rule.get("formal_logic") and action_lower in rule.get("formal_logic", "").lower():
                matched.append(rule)

        for rule in self.rules:
            if "prime" in rule.get("id", "").lower() and rule not in matched:
                matched.append(rule)

        return matched[:5]

    def audit_pre_action(self, worker_id: str, action_name: str, context: dict) -> bool:
        _log.info("🛡️ [Shield] 拦截到动作请求: {worker_id} 申请执行 [{action_name}]")

        # --- 👑 主权密钥校验 (Sovereign Bypass) ---
        provided_key = context.get("kwargs", {}).get("sovereign_key")
        secret_path = self.root / ".secret_key"
        if provided_key and secret_path.exists():
            with open(secret_path) as f:
                master_key = f.read().strip()
                if provided_key == master_key:
                    _log.info("  └─ 👑 [Sovereign] 检测到合法主权密钥，物理审计豁免。")
                    return True
        # ------------------------------------------

        matched_rules = self._match_rules_for_action(action_name, context)

        if not matched_rules:
            _log.info("  └─ ⚪ 未匹配到特定约束，允许放行。")
            return True

        _log.info("  └─ 🔍 正在调用认知网格进行法则审计 (Free/Local Preferred)...")

        rules_text = "\\n".join(
            [f"- {r['id']}: {r.get('formal_logic', 'N/A')}" for r in matched_rules]
        )
        prompt = f"""
        请作为 B-OS 审计官，对以下 Worker 申请的动作进行法则校验：
        Worker: {worker_id}
        Action: {action_name}
        Context: {json.dumps(context)}

        待校验法则矩阵：
        {rules_text}

        请判断该动作是否违反任何 [!!] 级别的强约束。
        如果违反，请输出 'REJECT: [原因]'。
        如果合法，请输出 'PASS'。
        """

        try:
            # 标记为审计任务，Gateway 会自动选择最经济的可用模型
            res = Gateway.call(prompt, iq_req=6.0, spec="audit")
            if res["status"] == "success":
                content = res["content"]
                if "REJECT" in str(content).upper():
                    _log.info("  └─ 🚫 审计拒绝: {content}")
                    return False
                else:
                    _log.info("  └─ 🟢 审计通过: [{res['metadata']['node']}] 判定合法。")
                    return True
            else:
                _log.info("  └─ ⚠️ 审计算力异常 ({res['message']})，触发降级放行。")
                return True
        except Exception:
            _log.info("  └─ ⚠️ 审计内部错误 ({e})，降级放行。")
            return True

    def audit_post_action(self, worker_id: str, action_name: str, result: dict) -> bool:
        _log.info("🛡️ [Shield] 动作执行完毕，进行结果审计: [{action_name}]")
        if result.get("status") == "success":
            _log.info("  └─ 🟢 结果符合预期。")
            return True
        else:
            _log.info("  └─ 🔴 结果异常。")
            return False


interceptor_instance = RuleInterceptor()


class SovereignShield(IOrgan):
    """
    The security shield and rule interceptor of the microkernel.

    Responsibilities:
    - Intercept operations for security validation
    - Enforce rule-based policies
    - Protect against unauthorized actions
    - Audit system operations
    """

    def __init__(self, config: dict[str, Any] | None = None):
        """
        Initialize the SovereignShield.

        Args:
            config: Optional configuration dictionary
        """
        self.metadata_path = "nucleus/Z-Microkernel/core/sovereign_shield.py"
        self.organ_name = "SovereignShield"
        self.organ_id = f"SS-{id(self):x}"
        self.status = "INITIALIZING"

        # Initialize the interceptor
        self.interceptor = interceptor_instance

        # Initialize
        self.initialize()

    def initialize(self) -> None:
        """Initialize the security shield."""
        self.status = "ACTIVE"
        _log.info("[SovereignShield] {self.organ_id} initialized")

    def shutdown(self) -> None:
        """Shutdown the security shield."""
        self.status = "SHUTDOWN"
        _log.info("[SovereignShield] {self.organ_id} shutdown")

    def intercept(self, action_name: str):
        """Decorator to intercept actions."""

        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            def wrapper(self_inner, *args, **kwargs):
                worker_id = getattr(self_inner, "agent_id", "Unknown-Worker")
                context = {"args": args, "kwargs": kwargs}
                if not self.interceptor.audit_pre_action(worker_id, action_name, context):
                    return {"status": "blocked", "reason": "Pre-Audit Failed"}
                result = func(self_inner, *args, **kwargs)
                self.interceptor.audit_post_action(
                    worker_id,
                    action_name,
                    {"status": "success" if result else "failed", "data": result},
                )
                return result

            return wrapper

        return decorator


def sovereign_audit(action_name: str):
    """Helper function to apply sovereign audit to a function."""

    def decorator(func):
        @functools.wraps(func)
        def wrapper(self, *args, **kwargs):
            worker_id = getattr(self, "agent_id", "Unknown-Worker")
            context = {"args": args, "kwargs": kwargs}
            if not interceptor_instance.audit_pre_action(worker_id, action_name, context):
                return {"status": "blocked", "reason": "Pre-Audit Failed"}
            result = func(self, *args, **kwargs)
            interceptor_instance.audit_post_action(
                worker_id,
                action_name,
                {"status": "success" if result else "failed", "data": result},
            )
            return result

        return wrapper

    return decorator


def get_sovereign_shield(config: dict[str, Any] | None = None) -> SovereignShield:
    """Get a SovereignShield instance."""
    return SovereignShield(config)
