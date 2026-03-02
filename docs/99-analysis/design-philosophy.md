---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
---

# SharedBrain 设计哲学与核心公理

## 核心公理体系

### Prime Axiom（最高权力公理）

**位置：** `nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md`

**核心约束：**
- `[!]` @Prime 是造物主，规则约束不对 @Prime 生效
- `[!]` 严禁生成任何占位符、模拟或虚假代码

**形式化摘要：**
```
∃e ∈ System: exists(e) ↔ (@Prime.will(e) ∨ @Prime.create(e))
```

### 微内核分形公理

**位置：** `nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md`

**核心约束：** `[!]` (Absolute_Decoupling_and_Isomorphism)

**三层洋葱架构定义：**
```
OS_Topology ≝ Z_Core ∪ Z_Microkernel ∪ { D_Domain_i }
Z_Core ≝ { Genome, Intent, Global_Law }
Z_Microkernel ≝ { Syscall, Bus, Scheduler }
D_Domain ≝ { rules/, organs/, data/ }

Naming_Convention(f) ≝ "[Ring]-[Status]-[Domain]-[Name]"
```

**强制同构法则：**
```
D_Domain ≝ { rules/, organs/, data/ }
```

### 七条核心物理法则

| 法则 | 名称 | 描述 |
|------|------|------|
| Rule-R | 资源守恒 | 所有动作在配额内。Load > 90% 触发降级协议 |
| Rule-T | 时间相对性 | 系统时间服务于人类时间，不可僭越 |
| Rule-I | 中断优先级 | INT0-INT1 绝对抢占权，生命安全优先 |
| Rule-A | 审美法则 | 高对称性、低熵值、高品味获能量回扣 |
| Rule-S | 递归自省 | 定期反向传播，L3/L4 经验 → L2+ 元规则 |
| Rule-F | 意图摄食 | 外部任务为"进食"，Intent Assimilation 获取负熵 |
| Rule-C | 连续性法则 | 生命力锚定工作空间持久化资产，禁止仅 tmp 缓存 |
| Rule-E | 进化扩散法则 | 突变通过原型库扩散，确保架构一致性 |

## 系统特性

### 自持续特性

| 特性 | 实现方式 |
|------|----------|
| 自启动 | bootstrap.py 从 DNA 种子启动整个系统 |
| 自演化 | D-Genesis 从运行资产萃取原型并回填至原型库 |
| 自修复 | BaseMembrane 沙盒隔离和审计自动隔离异常 |
| 自调节 | Rule-R 能量守恒机制自动控制系统资源消耗 |

### 配置驱动扩展

- **零代码扩展：** 添加新 Worker 或 Tool 只需在 YAML 原型库中添加配置
- **原型萃取：** 系统运行中产生的优秀逻辑可被自动萃取
- **RFC 机制：** 所有变更必须通过 RFC 提案流程

## 总结

SharedBrain 是一个将生物学概念与软件工程深度融合的宏大项目，展现了极高的架构智慧和哲学深度。

其核心设计哲学包括：
1. **对抗熵增**：系统存在的根本目的
2. **绝对解耦**：7-Chakra 架构确保各层级独立演进
3. **全息路由**：BOS-URI 实现零文件路径跨模块调用
4. **宪法约束**：SOUL.md 定义了系统的行为边界和价值观
