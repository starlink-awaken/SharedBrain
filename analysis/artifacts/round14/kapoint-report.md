---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Round14 综合场景卡点报告

**日期**: Round14 完成  
**工作流**: FullCycleWorkflow（Perception→Thinking→Planning→Execution→Verification→Reflection）

---

## 执行摘要

| 子任务 | 类型 | 状态 | 关键发现 |
|--------|------|------|----------|
| r14-baseline | 基础 | ✅ | D-Immunity 709✅；Nucleus 2522✅/1 flaky |
| r14-research | 调研 | ✅ | 58 文件含弃用导入，top4：worker_context/bos_uri/swarm/plugin_loader |
| r14-security | 安全 | ✅ | 11个S-rule违规，1个S105硬编码密钥，2个S608 SQL模式 |
| r14-coding | 编码 | ✅ | 新增 get_threat_score() API，8个新单测全过 |
| r14-verify | 验证 | ✅ | 717 passed，ruff clean，metadata_audit clean |

---

## 发现的卡点

### 🔴 KP-1: 全量测试 PTY 超时（基础设施卡点）
**现象**: `.venv/bin/python -m pytest tests/unit/` 全量运行（13000+ 测试）在 macOS 上常超过 120s timeout 无输出，需分段执行。  
**根因**: macOS PTY 缓冲 + pytest 大量子进程并发 + 无实时 flush 输出。  
**影响**: CI 验证需要分段策略，无法单命令验证。  
**建议**: 在 `pyproject.toml` 增加 `-p no:terminal` + `--forked` 模式；或改用 `pytest-xdist -n auto` 并行。

### 🟠 KP-2: 58 文件弃用导入债（调研发现）
**现象**: `nucleus.interfaces.*` 弃用 facade 仍有 58 个文件使用（会触发 DeprecationWarning）。  
**高频模块**: worker_context(19), bos_uri(18), swarm(13), plugin_loader(13)。  
**根因**: 迁移工作多轮进行，但以高信号/根层为优先，nucleus/organs 下的测试文件迁移进度落后。  
**建议**: 按模块批量迁移，优先处理 `organs/` 的 3 个生产文件，再处理 nucleus/organs 下测试文件。

### 🟡 KP-3: S105 硬编码密钥（安全发现）
**现象**: `organs/D-Immunity/organs/secret_shield.py:118` 中有 `secret = "sk-antigravity-test-12345"` 测试密钥触发 ruff S105。  
**根因**: 模块末尾的演示/烟测代码中硬编码了测试用密钥。  
**建议**: 改为 `os.getenv("TEST_SECRET", "sk-test-placeholder")` 或 `# noqa: S105`（若仅为示例）。

### 🟡 KP-4: S608 SQL 注入模式（安全发现）
**现象**: `persistent_rate_limiter.py` 和 `audit_trail_policy.py` 中的 f-string SQL 触发 S608。  
**评估**: 实际低风险（`column` 变量来自内部受控逻辑，非用户输入），但扫描工具告警。  
**建议**: 加 `# noqa: S608` 注释并添加内联安全说明；或使用 `VALID_COLUMNS` 白名单验证。

### 🟡 KP-5: test_bridge_with_limiter 测试状态污染（Nucleus flaky）
**现象**: 全量 nucleus 测试中 1 个失败；单独运行时通过。  
**根因**: `PersistentRateLimiter` 单例或全局状态在测试间未被清理（Singleton 泄漏）。  
**建议**: 在 `test_distributed_components.py` 中增加 `@pytest.fixture(autouse=True)` 清理 RateLimiter 单例状态。

---

## 优先修复建议

| 优先级 | 卡点 | 预估工作量 | 收益 |
|--------|------|------------|------|
| P0 | KP-5 Flaky test 隔离修复 | 小（1个fixture） | 消除随机失败 |
| P1 | KP-3 S105 硬编码密钥修复 | 小（1行改动） | 消除安全告警 |
| P1 | KP-2 弃用导入批量迁移（生产侧3文件） | 小 | 清理生产代码债 |
| P2 | KP-4 S608 noqa/白名单处理 | 小 | 降低安全扫描噪音 |
| P3 | KP-2 测试侧 55 文件批量迁移 | 中（批量变更） | 清零弃用告警 |
| P3 | KP-1 全量测试基础设施优化 | 中 | 提升CI可靠性 |

---

## 本轮新增能力

- **`ThreatResponseHandler.get_threat_score(source_id)`**: 返回指定来源的威胁评分摘要（次数/最高等级/分布/主导策略）。
- **完整测试覆盖**: 8个单测，覆盖边界条件（未知来源、等级升级、真实事件路径）。
- **安全扫描基线**: 首次对 D-Immunity 进行系统性 SAST 扫描，建立 11 个 violation 基线。
- **弃用导入清单**: 首次生成完整的弃用导入分域分量分析报告。
