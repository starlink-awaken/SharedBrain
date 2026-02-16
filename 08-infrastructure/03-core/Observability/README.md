---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 🔭 SharedBrain Observability Plane (M6)

## 模块概览

本模块 (M6) 负责 SharedBrain 系统的可观测性基础设施，包括指标 (Metrics)、日志 (Logs) 和链路追踪 (Traces)。

### 核心组件

1.  **OpenTelemetry Collector (OTel Collector)**
    - **角色**: 统一的数据采集、处理和导出代理。
    - **配置**: `collector_config.yaml`
    - **端口**:
        - `4317`: OTLP gRPC 接收端
        - `4318`: OTLP HTTP 接收端
        - `8889`: Prometheus Exporter (供 Prometheus 拉取)

2.  **Prometheus**
    - **角色**: 时序数据库，存储指标数据。
    - **配置**: `prometheus.yml`
    - **端口**: `9090` (Web UI)

### 快速开始

使用 Docker Compose 启动可观测性栈：

```bash
cd Infrastructure/Observability
docker-compose up -d
```

### 验证

1.  **OTel Collector 状态**: 访问 `http://localhost:13133` (Health Check)
2.  **Prometheus UI**: 访问 `http://localhost:9090`
3.  **发送测试数据**:

```bash
# 发送一条测试 Trace
curl -X POST http://localhost:4318/v1/traces \
  -H "Content-Type: application/json" \
  -d '{
    "resourceSpans": [{
      "resource": {
        "attributes": [{
          "key": "service.name",
          "value": { "stringValue": "test-service" }
        }]
      },
      "scopeSpans": [{
        "spans": [{
          "traceId": "5B8EFFF798038103D269B633813FC60C",
          "spanId": "EEE19B7EC3C1B174",
          "name": "test-span",
          "kind": 1,
          "startTimeUnixNano": "1544712660300000000",
          "endTimeUnixNano": "1544712660600000000"
        }]
      }]
    }]
  }'
```

### 安装依赖

```bash
pip install -r requirements.txt
```

### 使用埋点 (Instrumentation)

使用 `instrumentation.py` 提供的装饰器来为代码添加遥测功能：

```python
from Infrastructure.Observability.instrumentation import setup_telemetry, instrument_llm_call

# 初始化 (在应用启动时调用一次)
setup_telemetry("my-service")

# 埋点 LLM 调用
@instrument_llm_call(model_name="gpt-4")
def call_openai(prompt):
    # ... logic ...
    return {"content": "...", "usage": {"total_tokens": 100}}
```

### 目录结构

```
Infrastructure/Observability/
├── collector_config.yaml  # OTel Collector 配置文件
├── prometheus.yml         # Prometheus 配置文件
├── docker-compose.yaml    # 容器编排文件
└── README.md              # 本文档
```

### 维护者

- **Owner**: @Worker-Trae
- **Status**: Phase 1 (M6-1/M6-2 Completed)
