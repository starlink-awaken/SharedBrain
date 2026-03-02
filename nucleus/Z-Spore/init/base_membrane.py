"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.3.0
Owner: '@Prime'
Authority: Z-Spore/dna/R0-ACT-SYS-ST01-04_membrane_specification.md
Layer: L3
Constraint: "[!!] SYSTEM_BASE_SANDBOXED_WITH_METABOLIC_TAX"
---
"""
# 🧱 B-OS 基础细胞膜协议 (Base Membrane Protocol v1.3.0)
# 目的: 提供物理沙盒拦截、基于威胁等级的访问控制、以及强制性能量代谢（EU 计费）。

import os
import sqlite3
import sys
from abc import ABC, abstractmethod
from typing import Any

# --- [TSK-404] 智力审计沙盒 (Capability-Aware Sandbox) ---
_sandbox_active = False

def _report_threat(event_type: str, source: str, detail: str, level: int = 1) -> None:
    """物理记录安全威胁"""
    db_path = os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Immunity/data/threats.db")
    try:
        conn = sqlite3.connect(db_path)
        conn.execute(
            "INSERT INTO security_events (event_type, source_node, detail, threat_level) VALUES (?, ?, ?, ?)",
            (event_type, source, detail, level)
        )
        conn.commit()
        conn.close()
    except Exception: pass

def membrane_audit_hook(event: str, args: tuple[Any, ...]) -> None:
    if not _sandbox_active: return

    # 物理拦截逻辑
    if event in ("subprocess.Popen", "os.system", "os.exec", "os.posix_spawn"):
        is_authorized = False
        import traceback
        stack = traceback.extract_stack()
        for frame in stack:
            f_path = frame.filename
            if "Z-Microkernel" in f_path or "D-Execution" in f_path or "Z-Spore" in f_path:
                is_authorized = True
                break

        if not is_authorized:
            detail = f"Blocked {event} with args {args}"
            print(f"🛑 [Membrane Sandbox] 非法调用拦截: {detail}")
            _report_threat("UNAUTHORIZED_SYSCALL", os.environ.get("BOS_AGENT_ID", "UNKNOWN"), detail, level=3)
            raise PermissionError(f"Unauthorized execution of {event}. Incident reported.")

if not hasattr(sys, '_membrane_hook_installed'):
    try:
        sys.addaudithook(membrane_audit_hook)
        sys._membrane_hook_installed = True  # type: ignore[attr-defined]
    except Exception: pass

class BaseMembrane(ABC):
    def __init__(self, metadata_path: str) -> None:
        self._metadata_path = metadata_path
        self._agent_id = os.environ.get("BOS_AGENT_ID", "SYSTEM")
        self._activate_sandbox()

    def _activate_sandbox(self) -> None:
        global _sandbox_active
        _sandbox_active = True

    def ping(self) -> str: return "pong"

    def _constraint_check(self, action_type: str) -> bool:
        """[核心] 每一笔物理动作都必须经过代谢与审计"""
        # 1. 动态扣税 (跨膜税)
        self._deduct_metabolic_tax(action_type)
        return True

    # 标准 EU 操作类型集合（与 EnergyLedger.TAX_RATES 对齐）
    _KNOWN_OPERATIONS = frozenset({
        "MEMBRANE_CROSS", "SCPU_SUMMARY", "SCPU_FULL_INFERENCE",
        "DB_WRITE", "DB_READ", "EVOLUTION_COMMIT", "GENESIS_REBOOT",
    })

    def _deduct_metabolic_tax(self, action_type: str) -> None:
        """执行物理级 EU 扣费，使用 action_type 匹配正确税率。"""
        # 避免递归：如果是账本自己在操作，免税
        if "energy_ledger" in self._metadata_path:
            return

        # 规范化操作类型：已知操作直接使用，否则提取前缀或回退到 MEMBRANE_CROSS
        operation = action_type if action_type in self._KNOWN_OPERATIONS else "MEMBRANE_CROSS"

        try:
            # 动态加载账本以解耦（import 缓存，无重复开销）
            from energy_ledger import EnergyLedger  # type: ignore[import-not-found,unused-ignore]
            ledger = EnergyLedger()
            ledger.deduct_eu(self._agent_id, operation, ref_id=action_type)
        except Exception as e:
            # 扣费失败（余额不足/DB错误）→ 打印警告但不阻断非关键操作
            print(f"⚠️ [Membrane] 代谢扣费失败 op={operation}: {e}")

    @abstractmethod
    def validate_internal_state(self) -> None: pass
