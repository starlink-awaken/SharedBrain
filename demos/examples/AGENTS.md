---
Type: DomainNavigator
Layer: L2
Domain: demos/examples
Status: ACTIVE
Updated: 2026-03-25
Authority: 3
Keywords: [examples, demos, harness, samples]
---

# 📦 demos/examples/ — Example Scripts

## 📁 路由表

### 演示示例 (`demos/`)

| 文件 | 用途 | 说明 |
|------|------|------|
| `activation_demo.py` | 激活演示 | 系统激活流程 |
| `cli_mock_hello_world.py` | CLI 模拟演示 | Hello World 示例 |
| `committee_flow_demo.py` | 委员会流程演示 | 治理流程 |
| `feedback_loop_demo.py` | 反馈循环演示 | 反馈机制 |

### 测试框架示例 (`harness_v2/`)

| 文件 | 用途 | 说明 |
|------|------|------|
| `bootstrap.py` | 测试框架引导 | 测试初始化 |
| `demo_basic.py` | 基础演示 | 基础测试示例 |

### 系统级示例 (`root/`)

| 文件 | 用途 | 说明 |
|------|------|------|
| `multi_instance_config.yaml` | 多实例配置 | 配置文件示例 |
| `spawn_child_instance.py` | 创建子实例 | 实例管理示例 |

## 使用方式

```bash
# 运行演示示例
python demos/examples/demos/activation_demo.py
python demos/examples/demos/committee_flow_demo.py

# 运行测试框架示例
python demos/examples/harness_v2/demo_basic.py

# 运行系统级示例
python demos/examples/root/spawn_child_instance.py
```
