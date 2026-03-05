# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ System_Bus
# 内涵 ≝ {Routing, Scheduling, Communication}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ orchestrates(m, Communication)}
# 功能 ⊢ {RouteMessages, ScheduleTasks, ManageBus}
# =============================================================================

"""
---
Type: Interceptor
Status: ACTIVE
Version: 1.1.2
Owner: '@Keeper'
Authority: Z-Spore/dna/R0-ACT-SYS-XX01-03_immune_shield.md
Layer: L3
Constraint: "[!!] PRE_POST_AUDIT_HOOKS_V4"
---
"""
# 🛡️ 全息规则拦截器 v1.1.2 (Rule Interceptor)
# 职责: 拦截 Worker 的 Action，根据 rule_matrix.json 进行物理审计。
# 特性: 接入算力网格，使用本地/免费算力。

import functools
import importlib.util
import json
import os
import sys
from pathlib import Path
import logging

_log = logging.getLogger(__name__)

# --- 🚀 B-OS 神经自动接驳块 (Auto-Ignition) ---
def _auto_ignite():



# --- 🚀 B-OS 神经自动接驳块 (Auto-Ignition) ---
def _auto_ignite():
    root = os.environ.get("BOS_ROOT", os.getcwd())
    # 扫描所有器官路径以支持跨膜代谢
    paths = [
        os.path.join(root, "nucleus/Z-Microkernel/organs"),
        os.path.join(root, "nucleus/Z-Spore/engine"),
        os.path.join(root, "organs/D-Execution"),
        os.path.join(root, "organs/D-Memory"),
        os.path.join(root, "organs/D-Immunity"),
        os.path.join(root, "organs/D-Economy/organs"),
        os.path.join(root, "organs/D-Execution/organs"),
        os.path.join(root, "organs/D-Memory/organs"),
        os.path.join(root, "organs/D-Immunity/organs"),
    ]
    for p in paths:
        if os.path.exists(p) and p not in sys.path:
            sys.path.append(p)


_auto_ignite()
# ----------------------------------------------


def _load_gateway_class():
    root = os.environ.get("BOS_ROOT", os.getcwd())
    gateway_path = Path(root) / "nucleus" / "Z-Microkernel" / "organs" / "cognitive_gateway.py"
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

        rules_text = "\n".join(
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
        except Exception as e:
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


def sovereign_audit(action_name: str):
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


if __name__ == "__main__":

    class MockWorker:
        def __init__(self):
            self.agent_id = "@Test-Worker"

        @sovereign_audit("delete_core_dna")
        def run(self):
            return True

    worker = MockWorker()
    worker.run()
