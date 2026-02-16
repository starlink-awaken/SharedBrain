---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 10-support/INDEX.md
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



# Cronos Daemon 部署指南 (macOS)

## 1. 简介
本指南用于将 `Cronos` (SharedBrain 的心跳组件) 部署为 macOS 的后台守护进程 (`launchd`)。

## 2. 配置文件
- **位置**: `10-support/02-daemons/com.sharedbrain.cronos.plist`
- **服务名**: `com.sharedbrain.cronos`
- **日志**: `.sisyphus/logs/cronos.std*.log`

## 3. 部署步骤

### 3.1 复制配置文件
将 plist 文件复制到用户 LaunchAgents 目录：
```bash
cp 10-support/02-daemons/com.sharedbrain.cronos.plist ~/Library/LaunchAgents/
```

### 3.2 加载服务
```bash
launchctl load ~/Library/LaunchAgents/com.sharedbrain.cronos.plist
```

### 3.3 验证状态
```bash
launchctl list | grep cronos
```

### 3.4 卸载服务
```bash
launchctl unload ~/Library/LaunchAgents/com.sharedbrain.cronos.plist
```

## 4. 注意事项
- 确保 Python 路径正确 (`/usr/bin/python3` 或其他环境)。
- 确保日志目录存在 (`.sisyphus/logs/`)。
