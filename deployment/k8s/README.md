---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# SharedBrain B-OS — Kubernetes Deployment

Kubernetes manifests for deploying SharedBrain B-OS to a Kubernetes cluster.

## 端口说明

| Port | Name | 用途 |
|------|------|------|
| 7420 | rpc | FastAPI RPC endpoint |
| 8080 | health | Health / liveness endpoint |
| 7421 | mcp-sse | MCP HTTP/SSE endpoint |

## 前置条件

- Kubernetes 1.25+ (`kubectl version`)
- Metrics Server 已安装（HPA 依赖）：`kubectl top nodes`
- 已构建并推送镜像：`sharedbrain/bos:latest`
- 已创建 Secret（见下文）

## 快速部署

```bash
# 1. 创建 namespace（先于其他资源）
kubectl apply -f namespace.yaml

# 2. 部署所有资源
kubectl apply -f .

# 3. 确认状态
kubectl -n sharedbrain get all
```

## Secrets 配置

敏感配置（API keys 等）**不得**写入 ConfigMap，应通过 Secret 注入：

```bash
kubectl -n sharedbrain create secret generic bos-secrets \
  --from-literal=BOS_API_KEY=<your-api-key> \
  --from-literal=BOS_SECRET_TOKEN=<your-token>
```

然后在 `deployment.yaml` 中取消注释 `secretRef` 块：

```yaml
envFrom:
- configMapRef:
    name: bos-config
- secretRef:
    name: bos-secrets
```

## 验证方法

```bash
# Pod 状态
kubectl -n sharedbrain get pods -w

# 检查 readiness
kubectl -n sharedbrain describe deployment sharedbrain-bos

# 端口转发测试（本地）
kubectl -n sharedbrain port-forward svc/sharedbrain-bos 8080:8080 &
curl http://localhost:8080/health

kubectl -n sharedbrain port-forward svc/sharedbrain-bos 7420:7420 &
curl http://localhost:7420/ready

# HPA 状态
kubectl -n sharedbrain get hpa sharedbrain-bos-hpa

# 查看日志
kubectl -n sharedbrain logs -l app=sharedbrain-bos --tail=50
```

## 更新镜像

```bash
kubectl -n sharedbrain set image docs/deployment/sharedbrain-bos bos=sharedbrain/bos:<new-tag>
kubectl -n sharedbrain rollout status docs/deployment/sharedbrain-bos
```

## 回滚

```bash
kubectl -n sharedbrain rollout undo docs/deployment/sharedbrain-bos
```

## 清理

```bash
# 删除所有资源（保留 namespace）
kubectl -n sharedbrain delete -f .

# 完全清除（含 namespace）
kubectl delete namespace sharedbrain
```

## 文件说明

| 文件 | 说明 |
|------|------|
| `namespace.yaml` | 创建 `sharedbrain` namespace |
| `configmap.yaml` | 非敏感运行时配置 |
| `deployment.yaml` | Pod 定义，含 liveness/readiness probes |
| `service.yaml` | ClusterIP Service，内部路由 |
| `hpa.yaml` | HPA：CPU 70% / Memory 80%，min=2 max=10 |
| `pvc.yaml` | 应用数据 PVC (`bos-data-pvc`) |
| `pvc-logs.yaml` | 日志持久化 PVC (`bos-logs-pvc`, 20 Gi) — OPS-LOG-01 |
| `cronjob-backup.yaml` | 每日备份 CronJob + 备份 PVC (`bos-backup-pvc`, 100 Gi) — OPS-BACKUP-01 |
| `rbac.yaml` | ServiceAccount / RBAC |
| `networkpolicy.yaml` | 网络策略 |

---

## OpenTelemetry 分布式追踪 (OPS-OTel-01)

B-OS 内置 OTel 追踪支持，**无硬依赖**：未安装 `opentelemetry-sdk` 时自动降级为 NoOp tracer，不影响启动。

### 快速启用

```bash
# 安装可选依赖
pip install \
  opentelemetry-sdk>=1.24.0 \
  opentelemetry-exporter-otlp-proto-grpc>=1.24.0

# 在 ConfigMap 或 Secret 中设置端点
kubectl -n sharedbrain patch configmap bos-config \
  --patch '{"data":{"OTEL_EXPORTER_OTLP_ENDPOINT":"http://otel-collector:4317","OTEL_SERVICE_NAME":"sharedbrain-bos"}}'
```

### 相关环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `OTEL_EXPORTER_OTLP_ENDPOINT` | _(空)_ | gRPC 端点，如 `http://otel-collector:4317`；为空时使用 ConsoleSpanExporter |
| `OTEL_SERVICE_NAME` | `sharedbrain-bos` | OTel `service.name` 资源属性 |

### 与 OpenTelemetry Collector 集成（示例）

```yaml
# 在 deployment.yaml 的 env 块中添加
- name: OTEL_EXPORTER_OTLP_ENDPOINT
  valueFrom:
    configMapKeyRef:
      name: bos-config
      key: OTEL_EXPORTER_OTLP_ENDPOINT
```

---

## 备份策略 — CronJob (OPS-BACKUP-01)

`cronjob-backup.yaml` 包含：
- **PVC** `bos-backup-pvc`（100 Gi）：存储备份归档文件
- **CronJob** `bos-backup`：每日 02:00 UTC 运行，自动保留最近 7 天备份

### 部署备份

```bash
kubectl apply -f docs/deployment/k8s/cronjob-backup.yaml
# 验证
kubectl -n sharedbrain get cronjob bos-backup
```

### 手动触发备份（用于测试）

```bash
kubectl -n sharedbrain create job --from=cronjob/bos-backup manual-backup-$(date +%s)
kubectl -n sharedbrain logs -l job-name=manual-backup-$(date +%s) -f
```

### 检查备份文件

```bash
# 查看备份 PVC 中的文件（挂载到临时 Pod）
kubectl -n sharedbrain run inspect-backup --rm -it \
  --image=alpine:3.19 \
  --overrides='{"spec":{"volumes":[{"name":"b","persistentVolumeClaim":{"claimName":"bos-backup-pvc"}}],"containers":[{"name":"c","image":"alpine:3.19","command":["ls","-lah","/backup"],"volumeMounts":[{"name":"b","mountPath":"/backup"}]}]}}' \
  -- ls -lah /backup
```

---

## 日志持久化 (OPS-LOG-01)

`pvc-logs.yaml` 创建 `bos-logs-pvc`（20 Gi），挂载至 `/app/logs`，替代原有的 `emptyDir`。

**优势**：Pod 重启后日志不丢失；支持外部日志收集器（Fluentd / Loki 等）直接挂载 PVC。

```bash
# 部署日志 PVC（deployment.yaml 已引用该 PVC）
kubectl apply -f docs/deployment/k8s/pvc-logs.yaml
kubectl apply -f docs/deployment/k8s/deployment.yaml

# 验证
kubectl -n sharedbrain get pvc bos-logs-pvc
```
