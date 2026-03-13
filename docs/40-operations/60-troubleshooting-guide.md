---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 60-troubleshooting-guide.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# 故障排查指南

> **文档类型**: P0 - 故障排查标准
> **最后更新**: 2026-03-05
> **适用版本**: Harness V2 (2.0.0+)

---

## 📋 目录

1. [排查方法论](#排查方法论)
2. [启动失败](#启动失败)
3. [API 问题](#api-问题)
4. [数据库问题](#数据库问题)
5. [Redis 问题](#redis-问题)
6. [LLM API 问题](#llm-api-问题)
7. [性能问题](#性能问题)

---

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

---

## 启动失败

### 症状 1: 容器反复重启

**诊断**:
```bash
# 查看重启原因
docker compose logs harness-core | grep -i error

# 检查退出码
docker inspect --format='{{.State.ExitCode}}' harness-core
```

**可能原因和解决方案**:

| 退出码 | 原因 | 解决方案 |
|--------|------|---------|
| 1 | 应用错误 | 查看日志中的 traceback |
| 127 | 命令未找到 | 检查 Dockerfile |
| 137 | OOMKilled | 增加内存限制 |
| 143 | 被 SIGTERM 杀死 | 检查健康检查 |

### 症状 2: 数据库连接失败

**错误信息**:
```
psycopg2.OperationalError: could not connect to server
```

**解决方案**:
```bash
# 1. 检查数据库服务
docker compose ps postgres

# 2. 查看数据库日志
docker compose logs postgres

# 3. 测试网络连通性
docker compose exec harness-core nc -zv postgres 5432

# 4. 检查环境变量
docker compose exec harness-core env | grep DATABASE
```

### 症状 3: 端口冲突

**错误信息**:
```
Error starting userland proxy: listen tcp 0.0.0.0:8000: bind: address already in use
```

**解决方案**:
```bash
# 1. 查找占用进程
lsof -i :8000

# 2. 杀死占用进程
kill -9 <PID>

# 3. 或修改端口
# 编辑 docker-compose.yml:
# ports:
#   - "8001:8000"  # 使用其他端口
```

---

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

---

## 数据库问题

### 症状 1: 连接数过多

**诊断**:
```bash
# 查看当前连接
docker compose exec postgres psql -U bos -d sharedbrain -c "SELECT * FROM pg_stat_activity"

# 统计连接数
docker compose exec postgres psql -U bos -d sharedbrain -c "SELECT count(*) FROM pg_stat_activity"
```

**解决方案**:
```bash
# 1. 杀死空闲连接
docker compose exec postgres psql -U bos -d sharedbrain <<EOF
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE state = 'idle' AND pid <> pg_backend_pid();
EOF

# 2. 增加最大连接数
# 编辑 postgresql.conf: max_connections = 200
```

### 症状 2: 慢查询

**诊断**:
```bash
# 启用慢查询日志
docker compose exec postgres psql -U bos -d sharedbrain <<EOF
ALTER SYSTEM SET log_min_duration_statement = 1000;
SELECT pg_reload_conf();
EOF

# 查看慢查询
docker compose logs postgres | grep "duration:"
```

**解决方案**:
```bash
# 1. 分析查询计划
docker compose exec postgres psql -U bos -d sharedbrain <<EOF
EXPLAIN ANALYZE SELECT * FROM your_table WHERE ...;
EOF

# 2. 添加索引
docker compose exec postgres psql -U bos -d sharedbrain <<EOF
CREATE INDEX CONCURRENTLY idx_name ON table_name(column_name);
EOF
```

### 症状 3: 磁盘空间不足

**诊断**:
```bash
# 检查数据库大小
docker compose exec postgres psql -U bos -d sharedbrain <<EOF
SELECT pg_size_pretty(pg_database_size('sharedbrain'));
EOF

# 检查 WAL 日志
docker compose exec postgres du -sh /var/lib/postgresql/data/pg_wal
```

**解决方案**:
```bash
# 1. 清理 WAL 日志
docker compose exec postgres psql -U bos -d sharedbrain <<EOF
SELECT pg_switch_wal();
EOF

# 2. 执行 VACUUM
docker compose exec postgres psql -U bos -d sharedbrain <<EOF
VACUUM FULL;
EOF
```

---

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

---

## LLM API 问题

### 症状 1: API 认证失败

**错误信息**:
```
401 Unauthorized: Invalid API key
```

**解决方案**:
```bash
# 1. 验证 API 密钥
curl -X POST https://api.anthropic.com/v1/messages \
  -H "Authorization: Bearer $ANTHROPIC_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "claude-3-5-sonnet-20241022", "max_tokens": 10, "messages": [{"role": "user", "content": "Hi"}]}'

# 2. 检查环境变量
docker compose exec harness-core env | grep ANTHROPIC

# 3. 更新密钥
docker compose exec harness-core bash -c 'export ANTHROPIC_API_KEY=new_key'
```

### 症状 2: 请求超时

**诊断**:
```bash
# 测试 API 延迟
time curl -X POST https://api.anthropic.com/v1/messages ...

# 查看超时日志
docker compose logs harness-core | grep -i timeout
```

**解决方案**:
```bash
# 1. 增加超时配置
# 编辑配置文件增加 timeout 值

# 2. 使用重试机制
# 代码中实现指数退避重试
```

### 症状 3: 速率限制

**错误信息**:
```
429 Too Many Requests
```

**解决方案**:
```bash
# 1. 实现限流
# 使用令牌桶或漏桶算法

# 2. 增加配额
# 联系 API 提供商增加限额

# 3. 使用缓存
# 缓存常用响应
```

---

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

---

## 日志分析

### 日志级别说明

| 级别 | 说明 | 何时使用 |
|------|------|---------|
| DEBUG | 调试信息 | 开发环境 |
| INFO | 一般信息 | 生产环境默认 |
| WARNING | 警告 | 需要注意但不影响运行 |
| ERROR | 错误 | 影响功能的问题 |
| CRITICAL | 严重错误 | 系统无法运行 |

### 日志搜索技巧

```bash
# 搜索错误
docker compose logs | grep -i error

# 搜索特定时间段
docker compose logs --since="2026-03-05T10:00:00" --until="2026-03-05T12:00:00"

# 搜索特定组件
docker compose logs harness-core | grep "symphony\|agent"

# 统计错误频率
docker compose logs | grep -c "ERROR"
```

---

## 升级支持

如果以上步骤无法解决问题:

1. 收集所有诊断信息
2. 查看 GitHub Issues
3. 联系技术支持
4. 提供完整的错误日志和复现步骤

---

## 相关文档

- [部署步骤](./45-detailed-deployment.md)
- [健康检查](./46-health-check-guide.md)
- [监控指标](../monitoring/52-metrics-definition.md)

---

**签署**: @Prime
**日期**: 2026-03-05
**版本**: 1.0.0
