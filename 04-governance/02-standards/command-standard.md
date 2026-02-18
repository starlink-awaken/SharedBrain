---
Type: Standard
Status: ACTIVE
Version: "1.0"
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: "2026-02-18"
Updated: "2026-02-18"
Layer: L2
Constraint: REQUIRED
---
## 0. 形式化摘要 ≝

```
Command standard ≝ { ... }
```



# ⌨️ SharedBrain 命令矩阵 (Command Matrix)

本标准定义了 SharedBrain 系统中所有可交互命令的分类、用途及调用规范。

---

## 1. 统一入口：`./brain` (对外网关)

面向 @Prime 和所有 Worker 的标准交互接口。

| 命令 | 别名 | 用途 | 适用角色 |
| :--- | :--- | :--- | :--- |
| `ask` | `提问` | 向系统下达意图，触发脉冲循环 | @Prime, All Workers |
| `sync` | `同步` | 同步最新的治理规则与标准 | All Workers |
| `find` | `检索` | 智能检索任务相关的上下文文件 | All Workers |
| `check` | `自检` | 运行 L1 级治理合规性检查 | All Workers |
| `audit` | `审计` | 运行 L2 级 SSOT 一致性审计 | High-Privilege Workers |
| `status` | `状态` | 查看系统生命体征 (Pulse, Load, Epoch) | All |
| `evolve` | `进化` | 触发层级晋升与架构演化逻辑 | High-Privilege Workers |
| `visualize` | `展示` | 生成系统架构与关系图谱 | All |
| `health` | `健康` | 运行全系统健康诊断 | High-Privilege Workers |

---

## 2. 系统网关：`_brain` (对内网关)

面向系统内核与高级维护者的底层接口，涉及破坏性或高风险操作。

| 命令 | 用途 | 约束 |
| :--- | :--- | :--- |
| `rbac` | 校验当前 Agent 的权限等级 | 自动调用 |
| `audit-log` | 查看详细的系统审计流 | High-Privilege Only |
| `purge-cache` | 清理系统缓存与临时文件 | Maintenance Mode |
| `seal-l0` | 重新计算并加固 L0 文件的加密密封 | @Prime Only |
| `reboot` | 强制重启 Neural Pulsar 守护进程 | @Prime Only |

---

## 3. 开发接口：`Makefile`

面向开发者和环境维护者的底层指令。

| 命令 | 用途 | 备注 |
| :--- | :--- | :--- |
| `make install` | 安装生产环境依赖 | |
| `make test` | 运行全量自动化测试 | |
| `make lint` | 运行代码风格检查 | |
| `make clean` | 清理构建产物与缓存 | |
| `make graph` | 生成物理目录结构图 | |

---

## 4. 调用规范 (Invocation Standards)

1.  **优先使用网关**: 严禁直接调用 `10-support/01-scripts/` 下的原始脚本，除非正在进行脚本开发。
2.  **治理同步优先**: 在执行任何修改系统文件的任务前，必须先运行 `./brain sync`。
3.  **自检闭环**: 任何任务交付 (DELIVERY) 前，必须通过 `./brain check` 验证。
4.  **审计留痕**: 任何通过 `_brain` 执行的操作将自动触发强制审计记录。

---
*维护者: @Worker-Antigravity*
# Meta-Mechanism: 06-context/01-rfc/active/rfc--discussion-to-protocol-mechanism--20260216.md
