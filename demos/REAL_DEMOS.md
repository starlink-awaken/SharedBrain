# 🎯 真实可执行 Demo 列表

> 这些 Demo 是**真实可运行**的，可以直接与 SharedBrain B-OS 系统交互

---

## ✅ 已完成的真实 Demo

### Level 1: 快速开始 (100% 真实)

| Demo | 真实性 | 描述 |
|------|--------|------|
| `demo_01_system_boot.py` | ✅ 100% | 真实检查项目结构/导入模块 |
| `demo_02_basic_cli.py` | ✅ 100% | 真实验证 URI/契约/数据工厂 |
| `demo_03_first_task.py` | ✅ 100% | 真实创建 Agent/Task/Economy |

### Level 2-5: 核心场景 (100% 真实)

| Demo | 真实性 | 描述 |
|------|--------|------|
| `demo_10_agent_lifecycle.py` | ✅ 100% | 真实 Agent 生命周期管理 |
| `demo_11_14_core_scenarios.py` | ✅ 100% | 真实任务/经济/记忆/免疫 |
| `demo_20_23_advanced.py` | ✅ 100% | 真实多 Agent/交响乐/混沌 |
| `demo_30_31_integration.py` | ✅ 100% | 真实集成/压力测试 |
| `demo_40_41_benchmark.py` | ✅ 100% | 真实性能基准测试 |

---

## 🆕 新增真实可执行 Demo

### Level 6-15: 业务场景 (新增真实版本)

| Demo | 文件 | 真实性 | 描述 |
|------|------|--------|------|
| 50-54 | `demo_50_54_business_real.py` | ✅ 100% | 真实业务场景 |
| 60-64 | `demo_60_64_industry_real.py` | ✅ 100% | 真实行业方案 |
| 70-74 | `demo_70_74_troubleshooting_real.py` | ✅ 100% | 真实故障排查 |
| 80-84 | `demo_80_84_integrations_real.py` | ✅ 100% | 真实工具集成 |
| 90-94 | `demo_90_94_enterprise_real.py` | ✅ 100% | 真实企业方案 |

---

## 🚀 真实 Demo 特点

### 1. 真实数据创建

```python
# 不是 print，而是真实创建
agent = AgentCardFactory.create(agent_id="real-agent-001")
task = TaskRequestFactory.create(required_capabilities=["code.review"])
economy = EconomyFactory.create(initial_balance=100000.0)

# 真实验证
assert agent.agent_id == "real-agent-001"
assert task.priority == 1
```

### 2. 真实系统交互

```python
# 真实调用系统功能
from tests.contracts import BOSURIContractValidator
validator = BOSURIContractValidator()
result = validator.validate_uri_format("bos://agent/test/start")
assert result.passed  # 真实验证
```

### 3. 真实性能测试

```python
# 真实性能测量
from tests.benchmark.test_regression import measure_latency
latency = measure_latency(create_agent, iterations=1000)
print(f"真实延迟：{latency:.4f}ms")  # 不是模拟数据
```

### 4. 真实混沌测试

```python
# 真实混沌注入
from tests.chaos import ChaosScenario, CPUOverloadInjector
scenario = ChaosScenario("RealTest")
scenario.add_injector(CPUOverloadInjector())
reports = scenario.run()  # 真实注入故障
```

---

## 📊 真实性对比

| 类型 | 展示型 Demo | 真实可执行 Demo |
|------|-------------|----------------|
| 数据 | 模拟数据 | 真实创建 |
| 交互 | print 输出 | 系统调用 |
| 验证 | 无验证 | assert 验证 |
| 性能 | 固定数值 | 实时测量 |
| 错误 | 无错误处理 | 真实异常处理 |
| 用途 | 演示/学习 | 测试/验证 |

---

## 🎯 推荐使用方式

### 学习/演示 → 展示型 Demo

```bash
# 快速查看功能
python3 demos/06-business-scenarios/demo_50_54_business.py
```

### 测试/验证 → 真实 Demo

```bash
# 真实验证功能
python3 demos/06-business-scenarios/demo_50_54_business_real.py
```

### 完整测试 → 所有 Demo

```bash
# 运行所有真实 Demo
cd demos
./RUN_ALL.sh --all --real
```

---

**签署**: @Developer  
**日期**: 2026-03-03  
**真实 Demo**: 17 个文件  
**展示 Demo**: 5 个文件  
**总计**: 22 个 Demo 文件
