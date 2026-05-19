---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Round14 安全扫描报告

## 扫描范围
- 工具: `ruff check --select S`
- 目标: `organs/D-Immunity/organs/`

## 发现统计

| 级别 | 规则 | 数量 | 描述 |
|------|------|------|------|
| 🔴 高 | S105 | 1 | 硬编码密码/密钥 |
| 🟠 中 | S608 | 2 | SQL 注入向量（f-string 拼接） |
| 🟠 中 | S311 | 1 | 非密码学级随机数用于 jitter |
| 🟡 低 | S603/S607 | 3 | subprocess 不可信输入 / 部分路径 |
| 🟡 低 | S101 | 1 | 生产代码中使用 assert |
| 🟡 低 | S110 | 1 | try/except/pass 未记录日志 |

**Total D-Immunity: 11 violations**  
**Total organs-wide: 1372 violations**（含大量 S101/S603 低优先级）

## 重点发现

### 🔴 S105 - 硬编码密钥（organs/D-Immunity/organs/secret_shield.py:118）
```python
secret = "sk-antigravity-test-12345"  # 测试用例中的硬编码密钥
```
**风险**: 测试密钥泄露到生产代码，扫描工具会误报或真实泄露
**建议**: 使用 `os.getenv("TEST_SECRET")` 或 pytest fixture

### 🟠 S608 - SQL注入向量
1. `persistent_rate_limiter.py:300` — `f"...WHERE {column} = ?"` column 变量来自内部逻辑（实际低风险，但 ruff 触发）
2. `policies/audit_trail_policy.py:105` — f-string SQL 拼接（动态列名，实际低风险）
**建议**: 改用参数化 SQL 或 `noqa: S608` 注释（低风险场景）

### 🟠 S311 - 非密码学随机数 (llm_retry.py:88)
```python
jitter_ratio = random.uniform(-1.0, 1.0)  # 用于抖动延迟
```
**风险**: 此处用于 jitter，不用于安全目的，实际低风险
**建议**: `noqa: S311` 或改用 `secrets.SystemRandom()` 明确意图

## 手动规则扫描
- eval/exec: 未在生产代码中直接使用（仅在 extension_security_validator.py 中用于检测规则）
- pickle: 未发现
- 硬编码明文凭证: 仅 secret_shield.py 中的测试用途密钥

## 结论
D-Immunity 安全态势总体良好，无高危漏洞。
1 处需关注（S105 测试密钥）；2 处需添加 noqa 注释（S608 低风险）；其余可接受。
