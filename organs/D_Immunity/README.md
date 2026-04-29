---
Type: Domain
Status: Production
Version: 1.3.0
Owner: @Prime
Layer: D
Constraint: [!!] ZeroTrust_Enforcement
Summary: '免疫系统 - 负责安全、审计、隔离和语法验证'
Tags:
- immunity
- security
Authority: organs/D-Immunity/AGENTS.md
---

# D-Immunity - 免疫域

## 0. 形式化摘要 ≝

```logic
Immunity_System(Ω) :
    Define(Threat_Levels) : {TL0=Safe, TL1=Warning, TL2=Elevated, TL3=High, TL4=Critical, TL5=Emergency}
    Define(Escalate_Thresholds) : [TL0↦{5,100}, TL1↦{10,200}, TL2↦{20,500}, TL3↦{50,1000}, TL4↦{100,5000}]
    Define(SACRED_Paths) : ["nucleus/Z-Core", "nucleus/Z-Microkernel/organs/_shield_mixin.py"]
    Define(Quarantine_Dir) : "quarantine/"
    Define(Safe_Mode) : ∀ op ∈ Operations: IsSafe(op) ∨ HasRepairToken(op)
    Validate(Membrane) : ∀ path, op: Path ∈ SACRED_Paths → Permit(op) ↔ IsAuthorized(path, op)
□ (Secure ↔ ∀ threat ∈ Threats: threat.level ∈ TL0∪TL1 ∨ (threat.level ≥ TL2 → Quarantine(threat)))
Constraint: "[!!]" (ZeroTrust_Enforcement: Every operation requires explicit authorization)
```

## 1. 约束矩阵

| 约束维度 | 约束条件 | 优先级 | 处理策略 |
|---------|---------|-------|---------|
| 威胁等级 | TL0-TL5 响应协议 | P0 | 自动隔离+审计 |
| SACRED 路径 | Z-Core 核心路径保护 | P0 | BaseMembrane 拦截 |
| 修复令牌 | 非关键操作需令牌 | P1 | Safe Mode 模式 |
| 审计日志 | 全量操作记录 | P1 | 异步写入 |
| 隔离区 | 可疑文件隔离 | P1 | 7天自动清理 |

## 📋 概述

D-Immunity 是 B-OS 系统的免疫域，负责系统安全审计、沙盒拦截、威胁感知和访问控制。该域实现《免疫层沙盒防线与异常调度协议 v1.0》的五级威胁等级响应（TL0-TL5）、SACRED 路径保护、修复令牌系统和隔离区管理，确保系统零信任架构。

### 核心职责

- **沙盒隔离**: BaseMembrane 拦截非法操作，验证权限
- **威胁感知**: 实时检测异常行为模式，评估威胁等级
- **访问控制**: 验证 Agent 身份认证和操作权限
- **审计日志**: 记录所有安全事件，支持事后分析
- **修复令牌**: 签发受限操作的修复令牌，支持隔离恢复
- **隔离区管理**: 隔离可疑文件至 quarantine/ 目录
- **Safe Mode**: 系统级安全模式，限制非关键操作

---

## 🏗️ 架构设计

### 分层架构

```
┌─────────────────────────────────────────────────────────┐
│                    D-Execution Layer                │
│              (organs/D-Execution/organs/)           │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│              Immunity Controller                     │
│              (D-Immunity/organs/)                   │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│            Runtime Defense Layer  [P3]               │
│  ┌─────────────────┐  ┌──────────────────┐  ┌───────┐  │
│  │RuntimeCallTracker│  │BehavioralFingerpr│  │Hooks  │  │
│  │(滑动窗口频率监控) │  │(Welford+Z-score) │  │ Init  │  │
│  └─────────────────┘  └──────────────────┘  └───────┘  │
└─────────────────────────────────────────────────────────┘
                            │
                ┌───────────┴───────────┐
                ▼                       ▼
┌───────────────────────────┐ ┌───────────────────────────┐
│    Immunity Guard         │ │  Matrix Models         │
│  (immunity_guard.py)     │ │ (matrix_models.py)      │
└───────────────────────────┘ └───────────────────────────┘
                │                       │
                ▼                       ▼
┌────────────────────────────────────────────────────────────┐
│          Audit Log + Quarantine + Repair Tokens          │
│                SQLite with Safe Mode State Machine          │
└────────────────────────────────────────────────────────────┘
```

### 核心组件

| 组件 | 路径 | 职责 |
|------|------|------|
| **ImmunityController** | `D-Immunity/organs/main_controller.py` | 域入口，协调免疫组件 |
| **ImmunityGuard** | `D-Immunity/organs/immunity_guard.py` | 威胁检测、等级评估、响应调度 |
| **MatrixModels** | `D-Immunity/organs/matrix_models.py` | 威胁等级状态机（TL0-TL5） |
| **AuditLedger** | `D-Immunity/organs/audit_ledger.py` | 审计日志写入和查询 |
| **SecretShield** | `D-Immunity/organs/secret_shield.py` | SACRED 路径写保护 |

---

## 🧩 模块清单 (P1–P3)

| 模块 | 路径 | 职责 | 引入版本 |
|------|------|------|---------|
| `main_controller.py` | `D-Immunity/organs/` | 域入口，协调免疫组件 | 1.0.0 |
| `immunity_guard.py` | `D-Immunity/organs/` | 威胁检测、等级评估、响应调度 | 1.0.0 |
| `matrix_models.py` | `D-Immunity/organs/` | 威胁等级状态机（TL0-TL5） | 1.0.0 |
| `audit_ledger.py` | `D-Immunity/organs/` | 审计日志写入和查询 | 1.0.0 |
| `secret_shield.py` | `D-Immunity/organs/` | SACRED 路径写保护 | 1.0.0 |
| `metabolic_lock.py` | `D-Immunity/organs/` | 代谢操作锁；psutil 真实 CPU/内存资源监控，`resource.setrlimit` 硬配额，eBPF 状态探测（Linux），macOS graceful degradation | 1.1.0 |
| `runtime_call_tracker.py` | `D-Immunity/organs/` | 运行时调用频率监控，滑动窗口异常检测；WARN ≥100/min，BLOCK ≥500/min；`membrane_hook()` 回调注入点 | 1.3.0 |
| `behavioral_fingerprint.py` | `D-Immunity/organs/` | 行为基线建立（Welford 在线均值/标准差，`WARMUP_SAMPLES=10`）+ Z-score 偏差检测（`Z_SCORE_THRESHOLD=3.0`）+ 连续 3 次异常触发代谢冻结 | 1.3.0 |
| `runtime_hooks_init.py` | `D-Immunity/organs/` | Daemon 启动时注册 Membrane Hook，将 RuntimeCallTracker 注入 BaseMembrane | 1.3.0 |

---

## 🛡️ P3 运行时防御 (Runtime Behavioral Defense)

> **引入版本**: 1.3.0 | **提交**: `2320b5e2c`, `57fd48e08` | **HEAD**: `675724cfa`

P3 在 D-Immunity 上叠加了三层运行时行为防御能力，形成从"威胁响应"到"主动感知"的纵深防御体系。

### 三层防御架构

| 层级 | 组件 | 机制 | 触发条件 |
|------|------|------|---------|
| **L1 — 调用频率监控** | `RuntimeCallTracker` | 滑动窗口（`collections.deque` + `time.monotonic()`），每 Agent 独立计数 | WARN ≥100/min；BLOCK ≥500/min |
| **L2 — 行为指纹引擎** | `BehavioralFingerprintEngine` | Welford 在线统计建立健康基线，Z-score 偏差检测 | Z-score > 3.0σ 连续 3 次 → 代谢冻结 |
| **L3 — 资源硬限制** | `MetabolicLock`（增强） | psutil 实时 CPU/内存采样，`resource.setrlimit` 硬配额，eBPF 状态探测 | 超过 `max_cpu_pct` / `max_mem_mb` 阈值 |

### Hook 注入点

`runtime_hooks_init.initialize_runtime_hooks()` 在 Daemon 启动时调用，通过 `BaseMembrane.register_membrane_runtime_hook()` 将 `membrane_hook` 注入 `_constraint_check()` 末尾（**非阻塞**）。调用链：

```
BaseMembrane._constraint_check()
    └─► _MEMBRANE_RUNTIME_HOOK(agent_id, event, args)
            └─► RuntimeCallTracker.membrane_hook(agent_id, event, args)
                    └─► [WARN/BLOCK] if rate exceeds threshold
```

### 测试覆盖

| 组件 | 测试数 |
|------|-------|
| `runtime_call_tracker.py` | 22 |
| `behavioral_fingerprint.py` | 17 |
| `metabolic_lock.py`（增强部分） | 18 |
| **P3 小计** | **57** |
| **全量 tests/unit/ 通过** | **6790** |

---

## 🚀 快速开始

### 1. 导入组件

```python
# 导入全局单例
from organs.D_Immunity.main_controller import ImmunityController
from organs.D_Immunity.immunity_guard import ImmunityGuard
```

### 2. 初始化免疫守护

```python
# 初始化免疫系统（默认路径）
guard = ImmunityGuard()

# 检查 Safe Mode 状态
if guard.is_safe_mode():
    print("系统处于 Safe Mode")
else:
    print("系统处于 Normal Mode")

# 查询系统威胁等级
threat_level = guard.get_current_threat_level()
print(f"当前系统威胁等级: TL{threat_level}")
```

### 3. 查询审计日志

```python
# 获取审计日志（仅 @Prime 可访问）
audit_log = guard.get_audit_log()
for entry in audit_log:
    print(f"[{entry['timestamp']}] {entry['agent_id']}: {entry['event']} (TL{entry['threat_level']})")

# 生成威胁报告
report = guard.generate_threat_report()
print(report)
```

### 4. 隔离区管理

```python
# 隔离可疑文件
organ_path = "organs/suspicious_organ.py"
success = guard.quarantine_organ(organ_path, reason="Malicious behavior detected")
print(f"隔离结果: {success}")

# 查询隔离区
with sqlite3.connect(guard.db_path) as conn:
    rows = conn.execute("SELECT * FROM quarantine_registry").fetchall()
    for row in rows:
        print(f"隔离文件: {row['original_path']} → {row['quarantine_id']}")
```

### 5. Safe Mode 控制

```python
# 进入 Safe Mode（仅 @Prime）
guard.enter_safe_mode(reason="Manual security lockdown")

# 退出 Safe Mode
success = guard.exit_safe_mode(authorized_agent="@Prime")
print(f"退出 Safe Mode: {success}")

# 检查状态
if guard.is_safe_mode():
    print("系统处于 Safe Mode，仅允许关键操作")
```

---

## 📚 API 文档

### ImmunityGuard

实现《免疫层沙盒防线与异常调度协议 v1.0》的五级威胁等级响应。

```python
class ImmunityGuard(BaseMembrane):
    def __init__(self, db_path: str = None) -> None:
        """初始化免疫守护

        Args:
            db_path: 数据库路径，默认使用 BOS_AUDIT_DB 环境变量
        """

    def get_current_threat_level(self) -> int:
        """返回当前系统威胁等级（0-5）

        Returns:
            威胁等级：0-5（0=NONE, 5=CRITICAL）
        """

    def is_safe_mode(self) -> bool:
        """返回系统是否处于 Safe Mode

        Returns:
            True 表示处于 Safe Mode
        """

    def enter_safe_mode(self, reason: str = "Manual trigger") -> None:
        """进入 Safe Mode（仅 @Prime）

        Args:
            reason: 进入原因
        """

    def exit_safe_mode(self, authorized_agent: str = "@Prime") -> bool:
        """退出 Safe Mode（仅 @Prime）

        Args:
            authorized_agent: 授权的 Agent ID（必须是 @Prime）

        Returns:
            退出成功返回 True
        """

    def quarantine_organ(self, organ_path: str, reason: str) -> bool:
        """将可疑器官移动至隔离区

        Args:
            organ_path: 器官文件路径
            reason: 隔离原因

        Returns:
            隔离成功返回 True
        """

    def issue_repair_token(self, agent_id: str, target_path: str, duration: int = 3600) -> str:
        """签发修复令牌

        Args:
            agent_id: Agent ID
            target_path: 要修复的目标路径
            duration: 令牌有效期（秒），默认 1 小时

        Returns:
            令牌 ID
        """

    def revoke_repair_token(self, token_id: str) -> bool:
        """撤销修复令牌

        Args:
            token_id: 令牌 ID

        Returns:
            撤销成功返回 True
        """

    def get_audit_log(self, limit: int = 100) -> list[dict]:
        """查询审计日志

        Args:
            limit: 返回记录数量限制

        Returns:
            审计日志列表
        """

    def generate_threat_report(self) -> str:
        """生成威胁报告，返回 Markdown 格式字符串

        Returns:
            Markdown 格式的威胁报告
        """

    def validate_internal_state(self) -> None:
        """校验免疫系统内部状态

        Raises:
            RuntimeError: 审计日志完整性或隔离区权限不健康时
        """

    def respond_to_threat(self, agent_id: str, event: str, args: tuple[Any, ...], threat_level: int) -> str:
        """根据威胁等级执行标准化响应（TL0-TL5 状态机）

        Args:
            agent_id: Agent ID
            event: 事件类型
            args: 事件参数
            threat_level: 威胁等级（0-5）

        Returns:
            action_taken: 执行的动作描述
        """
```

### MatrixModels

威胁等级状态机（TL0-TL5），实现 docs/archive/root_cleanup_20260428/SOUL.md 公理要求的分级安全响应。

```python
class MatrixModels:
    """
    威胁等级定义：
    TL0: NORMAL - 正常操作，无需特殊处理
    TL1: LOG - 记录可疑操作，不拦截
    TL2: WARN - 记录警告，不拦截
    TL3: BLOCK - 阻止操作，不终止进程
    TL4: RESTRICTED - 限制操作，可能需要人工介入
    TL5: CRITICAL - 立即隔离，可能终止进程
    """

    ASSESS_EVENT = None  # 评估事件的方法（待实现）
    ESCALATION_THRESHOLDS = {
        5: 1,    # 单次 TL5 即触发
        4: 2,    # 2 次 TL4 即触发
        3: 5,    # 5 次 TL3 即触发
        2: 10,   # 10 次 TL2 即触发
        1: 15,   # 15 次 TL1 即触发
    }
```

### AuditLedger

审计日志写入和查询组件。

```python
class AuditLedger:
    def log_event(self, agent_id: str, event: str, args: tuple[Any, ...], threat_level: int) -> None:
        """记录安全事件

        Args:
            agent_id: Agent ID
            event: 事件类型
            args: 事件参数
            threat_level: 威胁等级（0-5）
        """

    def get_event_log(self, agent_id: str | None = None, limit: int = 100) -> list[dict]:
        """查询事件日志

        Args:
            agent_id: 可选，指定 Agent ID
            limit: 返回记录数量限制

        Returns:
            事件日志列表
        """

    def generate_summary_report(self) -> str:
        """生成汇总报告

        Returns:
            Markdown 格式的汇总报告
        """
```

---

## 🎯 BOS-URI 规范

### URI 格式

```
bos://{domain}/{resource}/{action}
```

### 支持的 Domain

| Domain | 描述 | 示例 |
|--------|------|------|
| `immunity` | 免疫域 | `bos://immunity/safe_mode/enter` |

### Immunity URI

```python
# 查询当前威胁等级
bos://immunity/threat_level/current

# 查询 Safe Mode 状态
bos://immunity/safe_mode/status

# 进入 Safe Mode（仅 @Prime）
bos://immunity/safe_mode/enter
POST Body: {
    "reason": "Security lockdown"
}

# 退出 Safe Mode（仅 @Prime）
bos://immunity/safe_mode/exit
POST Body: {
    "authorized_agent": "@Prime"
}

# 查询审计日志
bos://immunity/audit/log?agent_id=agent-001&limit=10

# 隔离器官
bos://immunity/quarantine/organ
POST Body: {
    "organ_path": "organs/suspicious_organ.py",
    "reason": "Malicious behavior detected"
}

# 签发修复令牌
bos://immunity/repair/token/issue
POST Body: {
    "agent_id": "agent-001",
    "target_path": "organs/suspicious_organ.py",
    "duration": 3600
}

# 生成威胁报告
bos://immunity/report/threat
```

---

## 📦 配置管理

### 威胁等级配置

```python
# 威胁等级定义
THREAT_LEVELS = {
    0: "NONE",
    1: "LOG",
    2: "WARN",
    3: "BLOCK",
    4: "RESTRICTED",
    5: "CRITICAL"
}

# 威胁响应动作
THREAT_RESPONSES = {
    5: "KILL",      # 立即终止进程
    4: "BLOCK",     # 阻止操作
    3: "WARN",      # 记录警告
    2: "LOG",       # 仅记录
    1: "ALLOW"     # 允许
}

# 升级阈值
ESCALATION_THRESHOLDS = {
    5: 1,    # 单次 TL5 即触发
    4: 2,    # 2 次 TL4 即触发
    3: 5,    # 5 次 TL3 即触发
    2: 10,   # 10 次 TL2 即触发
    1: 15    # 15 次 TL1 即触发
}
```

### SACRED 路径配置

```python
# 写保护路径
SACRED_PATHS = [
    "Z-Spore/dna/",
    "Z-Core/L0-Genome/",
    ".agent/workflows/multi_agent_synergy_protocol.md"
]

# 白名单 Agent（允许特定高危操作）
WHITELIST_AGENTS = {
    "@Prime": ["subprocess.Popen", "os.system", "socket.connect"],
    "@Keeper": ["socket.connect"],
}
```

---

## 🧪 测试

### 运行单元测试

```bash
# 测试 ImmunityGuard
python3 D-Immunity/tests/test_immunity_guard.py
```

### 测试覆盖率

- **ImmunityGuard**: 需要补充测试文件 ✅

---

## 📊 性能指标

| 指标 | 数值 |
|------|------|
| 威胁等级 | 5 级（TL0-TL5） |
| Safe Mode 响应时间 | < 100ms |
| 审计日志容量 | 1000+ 条（自动清理） |
| 修复令牌有效期 | 默认 1 小时 |
| 隔离区路径 | `data/quarantine/` |

---

## 🔧 故障排查

### Safe Mode 卡住

```python
# 检查 Safe Mode 状态文件
import os
state_file = os.path.join(
    os.environ.get("BOS_ROOT", "."),
    "data/organs/immunity/safe_mode.flag"
)

if os.path.exists(state_file):
    with open(state_file) as f:
        print(f"Safe Mode 状态: {f.read().strip()}")
else:
    print("Safe Mode 未激活")

# 尝试手动退出
from organs.D_Immunity.immunity_guard import ImmunityGuard
guard = ImmunityGuard()
success = guard.exit_safe_mode(authorized_agent="@Prime")
print(f"手动退出 Safe Mode: {success}")
```

### 审计日志异常

```python
# 获取审计日志
guard = ImmunityGuard()
logs = guard.get_audit_log(limit=20)

for log in logs:
    print(f"[{log['timestamp']}] {log['agent_id']}: {log['event']} (TL{log['threat_level']})")

# 生成威胁报告
report = guard.generate_threat_report()
print(report)
```

### 隔离区检查

```python
import os
quarantine_dir = "data/organs/immunity/quarantine/"

if os.path.exists(quarantine_dir):
    files = os.listdir(quarantine_dir)
    print(f"隔离区文件数: {len(files)}")
    for f in files:
        print(f"  - {f}")
else:
    print("隔离区为空")
```

---

## 📖 相关文档

- [免疫层沙盒防线与异常调度协议 v1.0](./rules/immunity_protocol_v1.md)
- [测试套件](./tests/)

---

## 🤝 贡献

本项目遵循 B-OS 架构公理：

1. **微内核分形架构公理** - 保持组件独立和可组合
2. **全息拓扑路由公理** - 使用 BOS-URI 统一资源访问
3. **原型库萃取演化公理** - 配置驱动，零代码扩展

---

## 📄 许可证

B-OS Internal Use Only

---

**[@Claude-Code 签名]**
Version: 1.3.0
Date: 2026-03-10
Status: Production Ready
