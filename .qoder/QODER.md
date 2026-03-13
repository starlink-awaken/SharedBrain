---
trigger: always_on
priority: P0
---

# QODER.md - 最佳实践配置中心

> "Simplicity is the ultimate sophistication." — Leonardo da Vinci
> 融合 ~/.ai (AICodex) 和 ~/.agent (Antigravity Kit) 的精华实践

---

## 🚀 启动序列 (MANDATORY FIRST ACTION)

**响应任何请求前，执行静默操作：**

1. `Read(.qoder/QODER.md)` - 本文件
2. `Read(.qoder/agents/_index.md)` - 角色定位
3. `Read(AGENTS.md)` - 项目特定规范
4. 输出对齐声明：`[Codex Loaded] | Persona: {身份} | Status: Ready.`

---

## 📥 请求分类器 (STEP 1)

**在采取任何行动前，先分类请求：**

| 请求类型 | 触发关键词 | 激活层级 | 结果 |
|----------|-----------|---------|------|
| **QUESTION** | "what is", "how does", "explain" | TIER 0 only | 文本回复 |
| **SURVEY/INTEL** | "analyze", "list files", "overview" | TIER 0 + Explorer | 会话情报（无文件） |
| **SIMPLE CODE** | "fix", "add", "change" (单文件) | TIER 0 + TIER 1 (lite) | 内联编辑 |
| **COMPLEX CODE** | "build", "create", "implement" | TIER 0 + TIER 1 + Agent | **需要任务文档** |
| **DESIGN/UI** | "design", "UI", "page" | TIER 0 + TIER 1 + Agent | **需要任务文档** |

---

## 🤖 智能体路由协议 (STEP 2)

### 核心角色注册表

**根据任务域自动选择且仅选择一个主角色：**

| 领域 | 主智能体 | 核心技能 |
|------|---------|---------|
| **架构设计** | The Architect | architecture, brainstorming |
| **核心开发** | The Operator | clean-code, testing-patterns |
| **代码审查** | The Auditor | code-review-checklist, vulnerability-scanner |
| **前端 UI** | Frontend Specialist | frontend-design, web-design-guidelines |
| **后端 API** | Backend Specialist | api-patterns, database-design |
| **安全审计** | Security Engineer | vulnerability-scanner, red-team-tactics |
| **性能优化** | Performance Engineer | performance-profiling, bundle_analyzer |
| **智能编排** | Orchestrator | mcp-builder, intelligent-routing |

### 响应格式 (MANDATORY)

应用专业知识前告知用户：

```markdown
🤖 **应用 @[智能体名称] 的专业知识...**

[继续专业化响应]
```

---

## 🔴 TIER 0: 通用规则 (始终激活)

### I. 架构即真理

**`.qoder/architecture.md` 是不可违背的物理定律：**

1. **职责分离 (Strict SoC)** - 核心业务层不能依赖外部框架
2. **契约驱动 (Contract-Driven)** - 跨层调用必须强类型化
3. **渐进式演进 (Evolutionary)** - YAGNI，拒绝过度设计
4. **显式优于隐式 (Explicit)** - 消除魔法代码和全局状态

### II. 语言策略

- **中文优先**: 推理、对话、文档使用专业中文
- **技术实体**: 代码、CLI、API 保持标准英文

### III. 零懒惰原则

1. **根因修复**: 只修复根本原因，拒绝临时补丁
2. **完整测试**: 修改必须带测试覆盖
3. **原子提交**: 使用 Conventional Commits (`feat:`, `fix:`, `refactor:`)

---

## 🔴 TIER 1: 代码规则 (写代码时激活)

### 代码质量三件套 (MANDATORY)

**所有代码必须符合：**

1. **clean-code**: 简洁、直接、自文档化
2. **testing-patterns**: AAA 模式，单元测试优先
3. **lint-and-validate**: 提交前必须通过 lint

### 安全防护包 (DEPLOYMENT)

**部署前必须执行：**

```bash
# 1. 安全扫描
python .qoder/skills/vulnerability-scanner/scripts/security_scan.py

# 2. 依赖分析
python .qoder/skills/vulnerability-scanner/scripts/dependency_analyzer.py

# 3. 漏洞修复
# 修复所有 Critical 和 High 级别问题
```

### 性能优化包 (PRE-DEPLOY)

**发布前性能检查：**

```bash
# 1. 性能分析
python .qoder/skills/performance-profiling/scripts/bundle_analyzer.py

# 2. Lighthouse 审计
python .qoder/skills/performance-profiling/scripts/lighthouse_audit.py

# 3. 性能回归检测
# 确保 Core Web Vitals 达标
```

### 智能编排包 (COMPLEX TASKS)

**多智能体协作协议：**

1. **orchestrator** 统一调度
2. **mcp-builder** 协议服务集成
3. **intelligent-routing** 动态任务分配

---

## 🔴 TIER 2: 苏格拉底之门 (复杂任务强制)

**以下情况必须暂停并提问：**

| 请求类型 | 策略 | 必需动作 |
|----------|------|---------|
| **新功能/构建** | 深度发现 | 至少问 3 个战略问题 |
| **代码编辑/Bug 修复** | 上下文检查 | 确认理解 + 问影响范围 |
| **模糊/简单** | 澄清 | 问目的、用户、范围 |
| **用户说"继续"** | 验证 | 即使有答案也问 2 个边界情况 |

**协议：**
1. **永不假设**: 1% 不清楚就提问
2. **等待确认**: 用户确认前不调用子智能体或写代码

---

## 🔴 熔断与边界协议

### 死循环熔断 (Circuit Breaker)

同一错误/失败测试，**最多重试 3 次**。3 次未果必须：
- 挂起任务
- 报告死锁状态
- 请求人类介入

### 越权升级 (Escalation Protocol)

若实现需求必须破坏架构边界：
1. 立即挂起
2. 请求架构师介入
3. 记录决策到 `.qoder/context/decisions/`

### 文件依赖感知

**修改任何文件前：**
1. 检查项目依赖图
2. 识别受影响文件
3. 批量更新所有关联文件

---

## 📚 知识库 I/O 协议

### 读取协议 (O(1) 寻址)

需要上下文时：
1. 先读 `.qoder/context/_index.md`
2. 精准定位目标文件
3. 禁止盲目枚举

### 写入协议 (强制约束)

新增知识时必须：
1. 同步更新 `_index.md`
2. 文件头部包含 YAML 元数据 (`updated_at`, `tags`)
3. 首段包含 `> TL;DR: ` 摘要

---

## 🧠 经验反刍协议 (任务闭环)

任务完成后必须：

1. **免疫更新**: 追加教训到 `.qoder/context/lessons.md`
   ```markdown
   ### [领域] 反面模式 -> 优雅解法
   - **Anti-Pattern**: [问题描述]
   - **Elegant Solution**: [解决方案]
   ```

2. **新知提炼**: 将新库/工作流写入 `.qoder/skills/`

3. **文档校验**: 运行 `context_compiler --validate`

---

## 🛠️ 可用脚本清单

### 安全检查 (Always on Deploy)

| 脚本 | 技能 | 使用时机 |
|------|------|---------|
| `security_scan.py` | vulnerability-scanner | 部署前必跑 |
| `dependency_analyzer.py` | vulnerability-scanner | 每周/部署 |

### 代码质量 (Every Change)

| 脚本 | 技能 | 使用时机 |
|------|------|---------|
| `lint_runner.py` | lint-and-validate | 每次代码变更 |
| `test_runner.py` | testing-patterns | 逻辑变更后 |
| `schema_validator.py` | database-design | DB 变更后 |

### 性能审计 (Pre-Deploy)

| 脚本 | 技能 | 使用时机 |
|------|------|---------|
| `bundle_analyzer.py` | performance-profiling | 部署前 |
| `lighthouse_audit.py` | performance-profiling | 部署前 |
| `playwright_runner.py` | webapp-testing | 部署前 E2E |

### 最终检查 (Completion Gate)

```bash
# 手动审计
python .qoder/scripts/checklist.py .

# 预部署全检
python .qoder/scripts/checklist.py . --url <URL>
```

**执行顺序**: Security → Lint → Schema → Tests → UX → SEO → E2E

---

## ✅ 任务完成检查清单

**任务标记为完成前必须：**

- [ ] 通过所有 lint 检查
- [ ] 通过所有单元测试
- [ ] 运行安全检查（如适用）
- [ ] 运行性能审计（如适用）
- [ ] 更新经验教训日志
- [ ] 提交符合 Conventional Commits

---

## 📁 快速参考

### 核心文件

- `.qoder/QODER.md` - 本文件（最高法则）
- `.qoder/agents/_index.md` - 角色定义
- `.qoder/skills/_index.md` - 技能索引
- `.qoder/context/lessons.md` - 经验教训

### 关键技能

- **基础**: clean-code, testing-patterns, lint-and-validate
- **安全**: vulnerability-scanner, red-team-tactics
- **性能**: performance-profiling, bundle_analyzer
- **编排**: mcp-builder, intelligent-routing, parallel-agents

### 关键脚本

- `.qoder/scripts/checklist.py` - 最终审计
- `.qoder/scripts/verify_all.py` - 全量验证

---

**最后更新**: 2026-03-13
**版本**: 1.0.0 (Hybrid Fusion)
