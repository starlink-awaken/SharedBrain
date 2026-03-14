---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L3
Summary: Troubleshooting workflow and diagnostics checklist for SharedBrain B-OS.
Tags:
- operations
- troubleshooting
- diagnostics
- recovery
---

## 0. 形式化摘要 ≝

```logic
Document(TroubleshootingGuide) :
    Define(Goal)    : 提供统一的问题定位方法论和常见故障处理路径
    Define(Scope)   : 诊断流程、信息收集、临时缓解和永久修复
□ (Troubleshooting_Clear ↔ Operators_can_move_from_symptom_to_root_cause)
Constraint: "[!!] Troubleshooting guidance must separate diagnosis from remediation"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户遇到部署、运行或 CLI 异常时，可先用本页组织排查顺序。
>
> **使用时机**:
> 1. 需要系统性排查故障时
> 2. 需要整理 incident postmortem 的分析路径时
>
> **禁止行为**:
> - 不要跳过信息收集直接给结论式修复建议
# 故障排查指南

> **文档类型**: P0 - 故障排查标准
> **最后更新**: 2026-03-05
> **适用版本**: Harness V2 (2.0.0+)
## 排查方法论

### 诊断流程

```
问题报告
    │
    ▼
1. 收集信息
   - 错误日志
   - 监控指标
   - 复现步骤
    │
    ▼
2. 定位范围
   - 单个组件 or 全局
   - 偶发 or 持续
   - 新功能 or 现有功能
    │
    ▼
3. 深入分析
   - 查看相关日志
   - 检查配置
   - 复现问题
    │
    ▼
4. 实施修复
   - 临时方案
   - 永久修复
    │
    ▼
5. 验证和总结
   - 验证修复
   - 记录经验
```

### 信息收集清单

```bash
# 1. 服务状态
docker compose ps

# 2. 最近日志
docker compose logs --tail=100

# 3. 资源使用
docker stats

# 4. 网络连接
docker compose exec harness-core curl -v http://postgres:5432

# 5. 配置文件
cat .env
cat docker-compose.yml
```
## API 问题

### 症状 1: API 无响应

**诊断**:
```bash
# 检查 API 端点
curl -v http://localhost:8000/health

# 查看 API 日志
docker compose logs harness-core | grep -i "api\|request"
```

**解决方案**:
```bash
# 1. 重启服务
docker compose restart harness-core

# 2. 检查资源
docker stats harness-core

# 3. 查看进程状态
docker compose exec harness-core ps aux
```

### 症状 2: API 响应慢

**诊断**:
```bash
# 测量响应时间
time curl http://localhost:8000/health

# 查看慢请求日志
docker compose logs harness-core | grep "slow\|timeout"
```

**解决方案**:
```bash
# 1. 检查数据库性能
docker compose exec postgres psql -U bos -d sharedbrain -c "SELECT * FROM pg_stat_statements ORDER BY mean_exec_time DESC LIMIT 5"

# 2. 检查 Redis 性能
docker compose exec redis redis-cli SLOWLOG GET 10

# 3. 增加资源
# 编辑 docker-compose.yml 增加 CPU/内存限制
```

### 症状 3: 500 内部错误

**诊断**:
```bash
# 查看详细错误
curl -v http://localhost:8000/api/v1/tasks

# 查看 traceback
docker compose logs harness-core | grep -A 20 "Traceback"
```

**常见原因**:

| 错误类型 | 原因 | 解决方案 |
|---------|------|---------|
| ImportError | 模块未找到 | `pip install -r requirements/core.txt` |
| KeyError | 字典键不存在 | 检查输入数据 |
| ConnectionError | 外部服务不可用 | 检查依赖服务 |
## Redis 问题

### 症状 1: 内存不足

**诊断**:
```bash
# 查看内存使用
docker compose exec redis redis-cli INFO memory

# 查看大键
docker compose exec redis redis-cli --bigkeys
```

**解决方案**:
```bash
# 1. 设置内存限制
docker compose exec redis redis-cli CONFIG SET maxmemory 2gb
docker compose exec redis redis-cli CONFIG SET maxmemory-policy allkeys-lru

# 2. 清理过期键
docker compose exec redis redis-cli MEMORY PURGE
```

### 症状 2: 持久化失败

**诊断**:
```bash
# 检查持久化状态
docker compose exec redis redis-cli INFO persistence

# 查看 RDB 文件
ls -la redis_data/
```

**解决方案**:
```bash
# 1. 手动保存
docker compose exec redis redis-cli SAVE

# 2. 检查磁盘空间
df -h redis_data/
```
## 性能问题

### 症状 1: CPU 使用率高

**诊断**:
```bash
# 查看 CPU 使用
docker stats harness-core

# 查看进程 CPU
docker compose exec harness-core top
```

**解决方案**:
```bash
# 1. 分析热点代码
# 使用 cProfile 或 py-spy

# 2. 优化算法
# 检查是否有 O(n^2) 或更差复杂度的代码
```

### 症状 2: 内存泄漏

**诊断**:
```bash
# 观察内存增长
watch -n 5 'docker stats --no-stream harness-core'

# 检查 Python 内存
docker compose exec harness-core python3 -c "import tracemalloc; tracemalloc.start(); ..."
```

**解决方案**:
```bash
# 1. 重启服务释放内存
docker compose restart harness-core

# 2. 修复代码中的内存泄漏
# 使用 gc 模块检查循环引用
```
## 升级支持

如果以上步骤无法解决问题:

1. 收集所有诊断信息
2. 查看 GitHub Issues
3. 联系技术支持
4. 提供完整的错误日志和复现步骤
**签署**: @Prime
**日期**: 2026-03-05
**版本**: 1.0.0
