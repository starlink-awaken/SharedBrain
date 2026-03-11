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
kubectl -n sharedbrain set image deployment/sharedbrain-bos bos=sharedbrain/bos:<new-tag>
kubectl -n sharedbrain rollout status deployment/sharedbrain-bos
```

## 回滚

```bash
kubectl -n sharedbrain rollout undo deployment/sharedbrain-bos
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
