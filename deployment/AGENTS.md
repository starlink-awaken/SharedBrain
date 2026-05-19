---
Type: DomainNavigator
Layer: L2
Domain: Placeholder
Status: ACTIVE
Updated: 2026-05-11
Authority: 4
Compiled-From: []
Keywords: []
---

<!-- Parent: ../AGENTS.md -->
<!-- Generated: 2026-03-20 | Updated: 2026-03-20 -->

# deployment

## Purpose
部署配置与容器化配置目录。包含 Docker、Kubernetes、launchd 等部署相关配置文件。

## Key Files

| File | Description |
|------|-------------|
| `Dockerfile` | B-OS 容器镜像构建配置 |
| `docker-compose.yml` | 本地开发环境编排配置 |
| `sharedbrain-bos.service` | systemd 服务单元文件 |
| `com.sharedbrain.bos.plist` | macOS launchd 服务配置 |
| `install-launchd.sh` | launchd 服务安装脚本 |
| `prometheus.yml` | Prometheus 监控配置 |
| `alert_rules.yaml` | 告警规则配置 |

## Subdirectories

| Directory | Purpose |
|-----------|---------|
| `k8s/` | Kubernetes 部署清单 |

## For AI Agents

### Working In This Directory
- 修改部署配置前先理解目标部署环境（本地/生产）
- Docker 和 K8s 配置保持一致性
- 端口配置需与根 AGENTS.md 中的保留端口一致

### Testing Requirements
- 使用 `docker-compose config` 验证 docker-compose.yml 语法
- 使用 `kubectl apply --dry-run=client` 验证 K8s 清单

### Common Patterns
- 环境变量通过 `--env-file` 或 K8s ConfigMap 注入
- 健康检查端口固定为 8080
- API 端口固定为 7420
- MCP SSE 端口固定为 7421

## Dependencies

### Internal
- `nucleus/Z-Microkernel/infrastructure/bos_daemon/` - 守护进程入口点
- `config/` - 配置文件目录

### External
- Docker & Docker Compose
- Kubernetes (k8s)
- Prometheus

<!-- MANUAL: 部署相关的手动注释 -->


## 🗺️ 位置与职责
TBD

## 📁 路由表
TBD

## ✍️ 操作规范
TBD

## 🔗 依赖关系
TBD

## ✅ 验证与测试
TBD

## 📚 文档位置
TBD

## 🔄 如何更新本文件
TBD
