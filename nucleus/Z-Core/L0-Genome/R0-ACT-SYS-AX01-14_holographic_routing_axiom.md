---
Type: Axiom
Status: ACTIVE
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Protection: SACRED
Layer: L0
Constraint: '[!!] UNIFIED_ROUTING'
Membrane:
  Protocol: Routing_Contract_v1
  Interfaces:
  - name: resolve_uri
    hook: Z-Microkernel/organs/uri_router.py
    desc: 解析 bos:// 协议地址。
Class: Gene
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Core/L0-Genome/rules/R0-ACT-SYS-AX01-01_prime_axiom.md
Summary: '全息拓扑路由与寻址公理 - 定义 BOS-URI 统一资源标识符，禁止直接文件路径调用'
Tags:
- gene
- differentiated
---

# 🌐 14-全息拓扑路由与寻址公理 (Holographic Routing & Addressing Axiom)

## 🤖 AI Semantic Context
> **AI 指引**: 本公理定义了系统内所有资源的唯一合法寻址方式（BOS-URI）。严禁在代码中直接使用相对/绝对文件路径进行跨模块调用，一切交互必须通过 `bos://` 协议解耦。

## 0. 形式化摘要 ≝

```logic
// 1. 统一资源标识符 (BOS-URI)
BOS_URI ≝ "bos://" + Ring + "/" + Domain + "/" + Organ + ":" + Interface
Example ≝ "bos://l4/economy/ledger:get_balance"
Example_Gene ≝ "bos://l0/sys/axiom:read_axiom"

// 2. 路由原则
□ (Call(Source, Target) ⊢ uses(BOS_URI))
□ (Kernel.Router ⊢ resolves(BOS_URI) → Physical_Pointer)
```

## 1. 跨层级通信协议 (Inter-Layer Communication)

系统不再仅仅是 L3 调度 L4。L0-L4 的所有节点均在一个扁平的路由网络中，但受限于不同的访问方向：

### 1.1 业务降维通信 (L3/L4 之间)
通过 **微内核总线 (MembraneGateway/EventBus)** 路由。
支持动作：`Call (同步)`, `Publish/Subscribe (异步激素)`。

### 1.2 基因升维通信 (L4 访问 L0-L2)
通过 **系统工具箱 (PrimordialToolkit)** 封装的专用接口进行。
支持动作：`Query_Law (查询法则)`, `Propose_Mutation (提交突变草案)`。
**[!!] 拦截规则**: 下层器官（L3/L4）对上层基因（L0-L2）的修改请求，必须通过 `InquisitionEngine` 进行严格的 `Phase_Gate` 审计，或者直接物理阻断。

## 2. 寻址注册表 (The Registry)
所有的 URI 到物理路径的映射，必须静态编译在 `ACT-env.yaml` 或在系统点火时动态挂载到微内核路由表中。

---
*“只有当地址与物理位置脱钩，灵魂才能获得真正的自由。”*
