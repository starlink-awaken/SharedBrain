---
Status: ACTIVE
Version: 1.0
Created: 2026-02-15
Owner: @Worker-Antigravity
Authority: 08-infrastructure/INDEX.md
Layer: L4
Constraint: REQUIRED
---

# 🔭 SharedBrain Observability Dashboard

Streamlit dashboard for visualizing metrics collected by OTel and stored in Prometheus.

## 依赖

- `streamlit`
- `pandas`
- `requests`

## 启动

确保 Prometheus 正在运行 (默认 `localhost:9090`)。

```bash
cd Infrastructure/Observability
streamlit run dashboard.py
```

## 功能

- **LLM Metrics**: 请求速率、P95 延迟、Token 消耗。
- **RAG Metrics**: 检索请求速率。
- **System Health**: CPU/Memory 使用率 (需 OTel Collector hostmetrics)。
