---
updated_at: 2026-03-13
tags: [skills, workflows, tools]
---

# 🛠️ 技能路由索引 (Skills Routing Index)

> "A craftsman is only as good as his tools."

**TL;DR**: 执行特定动作前，精准读取以下路径以获取规范

---

## 📦 已安装技能包

### 基础包 (Foundation) - ALWAYS ACTIVE

| 技能 | 用途 | 激活时机 |
|------|------|---------|
| `clean-code` | 代码简洁性、自文档化 | 所有代码编写 |
| `testing-patterns` | AAA 模式、测试金字塔 | 编写测试时 |
| `lint-and-validate` | Lint 检查、格式验证 | 提交前 |

### 安全防护包 (Security) - DEPLOYMENT GATE

| 技能 | 脚本 | 使用时机 |
|------|------|---------|
| `vulnerability-scanner` | `security_scan.py` | 部署前必跑 |
| `vulnerability-scanner` | `dependency_analyzer.py` | 每周/部署 |
| `red-team-tactics` | 手动渗透测试 | 季度审计 |

### 性能优化包 (Performance) - PRE-DEPLOY

| 技能 | 脚本 | 使用时机 |
|------|------|---------|
| `performance-profiling` | `bundle_analyzer.py` | 部署前 |
| `performance-profiling` | `lighthouse_audit.py` | 部署前 |
| `webapp-testing` | `playwright_runner.py` | E2E 测试 |

### 智能编排包 (Orchestration) - COMPLEX TASKS

| 技能 | 用途 | 激活时机 |
|------|------|---------|
| `mcp-builder` | MCP 协议服务集成 | 跨系统协作 |
| `intelligent-routing` | 动态任务分配 | 多智能体任务 |
| `parallel-agents` | 并行执行优化 | 独立子任务 |

---

## 🔧 核心技能详解

### clean-code

**位置**: `~/.agent/skills/clean-code/`

**核心原则**:
```markdown
1. **简洁性**: 代码行数越少越好（在不牺牲可读性前提下）
2. **直接性**: 优先使用标准库，避免过度抽象
3. **自文档化**: 变量/函数名即文档，减少注释
4. **单一职责**: 一个函数只做一件事
5. **可测试性**: 易于单元测试覆盖
```

**检查清单**:
- [ ] 函数长度 < 20 行？
- [ ] 圈复杂度 < 5？
- [ ] 无魔法数字/字符串？
- [ ] 变量名清晰表达意图？
- [ ] 无重复代码（DRY）？

---

### testing-patterns

**位置**: `~/.agent/skills/testing-patterns/`

**测试金字塔**:
```
        /\          E2E (10%)
       /  \         用户旅程、关键路径
      /----\        
     /      \       Integration (20%)
    /--------\      域间协作、契约测试
   /          \     
  /------------\    Unit (70%)
 /              \   原子测试、纯函数
/----------------\
```

**AAA 模式模板**:
```python
def test_user_creation():
    # Arrange (准备)
    user_dto = CreateUserDTO(email="test@example.com", name="Test")
    
    # Act (执行)
    user = user_service.create(user_dto)
    
    # Assert (断言)
    assert user.email == user_dto.email
    assert user.is_active is True
    assert user.created_at is not None
```

**测试文件命名**:
- 单元测试：`test_m<N>_<feature>.py`
- 集成测试：`test_m<milestone>_<domain>.py`
- E2E 测试：`test_e2e_<journey>.py`

---

### lint-and-validate

**位置**: `~/.agent/skills/lint-and-validate/`

**强制命令**:
```bash
# Python (Ruff)
ruff check . 2>&1 | grep -v E902

# 类型检查 (如有 mypy)
mypy --strict src/

# 格式化
ruff format .

# 提交前钩子
git hooks pre-commit
```

**零容忍规则**:
- ❌ Lint 失败禁止提交
- ❌ 类型错误必须修复
- ❌ 格式化不一致视为 Bug

---

### vulnerability-scanner

**位置**: `~/.agent/skills/vulnerability-scanner/`

**扫描流程**:
```bash
# 1. 代码安全扫描
python .qoder/skills/vulnerability-scanner/scripts/security_scan.py

# 输出示例:
# Critical: 0 | High: 0 | Medium: 2 | Low: 5

# 2. 依赖漏洞分析
python .qoder/skills/vulnerability-scanner/scripts/dependency_analyzer.py

# 输出示例:
# Vulnerable dependencies:
# - requests@2.28.0 → 升级到 2.31.0
# - urllib3@1.26.0 → 升级到 1.26.17

# 3. 修复建议
# 优先修复 Critical 和 High 级别问题
```

**常见漏洞类型**:
- SQL 注入
- XSS (跨站脚本)
- CSRF (跨站请求伪造)
- 敏感信息泄露
- 不安全的反序列化

---

### performance-profiling

**位置**: `~/.agent/skills/performance-profiling/`

**性能预算 (2025 Standards)**:
```yaml
Core_Web_Vitals:
  LCP (Largest Contentful Paint): < 2.5s
  FID (First Input Delay): < 100ms
  CLS (Cumulative Layout Shift): < 0.1
  
Bundle_Size:
  JavaScript: < 250KB (gzip)
  CSS: < 50KB (gzip)
  Images: WebP/AVIF优先
  
Performance_Budget:
  Time to Interactive: < 3.5s
  Total Blocking Time: < 200ms
  Speed Index: < 3.4s
```

**审计命令**:
```bash
# Bundle 分析
python .qoder/skills/performance-profiling/scripts/bundle_analyzer.py

# Lighthouse 审计
python .qoder/skills/performance-profiling/scripts/lighthouse_audit.py

# 输出报告
# Performance: 95/100 ✓
# Accessibility: 100/100 ✓
# Best Practices: 100/100 ✓
# SEO: 100/100 ✓
```

---

### mcp-builder

**位置**: `~/.agent/skills/mcp-builder/`

**MCP (Model Context Protocol) 服务集成**:

**配置示例** (`~/.gemini/antigravity/mcp_config.json`):
```json
{
  "mcpServers": {
    "context7": {
      "command": "npx",
      "args": ["-y", "@upstash/context7-mcp", "--api-key", "${API_KEY}"]
    },
    "shadcn": {
      "command": "npx",
      "args": ["shadcn@latest", "mcp"]
    }
  }
}
```

**使用场景**:
- 跨系统数据同步
- 外部 API 集成
- 多智能体状态共享

---

### intelligent-routing

**位置**: `~/.agent/skills/intelligent-routing/`

**动态任务分配协议**:

```markdown
## 路由决策流程

1. **意图识别**: 分析用户请求的核心意图
2. **域检测**: 识别涉及的领域（前端、后端、安全等）
3. **智能体选择**: 匹配最合适的专家
4. **上下文构建**: 传递必要的背景信息
5. **结果聚合**: 整合多个智能体的输出

## 路由表示例

{
  "intent": "implement_feature",
  "domains": ["frontend", "backend"],
  "agents": ["Frontend-Specialist", "Backend-Specialist"],
  "orchestrator": "Orchestrator"
}
```

---

## 🚀 工作流中心

### Unified Workflow Hub

**位置**: `~/.agent/skills/Unified-Workflow-Hub/`

**标准工作流**:

#### 1. 新功能开发流程

```markdown
Phase 1: 需求分析 (@Architect)
  - 读取 PRD/需求文档
  - 提出苏格拉底式问题
  - 输出技术方案

Phase 2: 方案设计 (@Architect + @Backend + @Frontend)
  - API 契约设计
  - 数据库模型设计
  - UI/UX原型

Phase 3: 实现 (@Operator)
  - TDD: 先写测试
  - 最简实现
  - 持续集成

Phase 4: 审查 (@Auditor)
  - 代码审查
  - 架构对齐检查
  - 安全审计

Phase 5: 部署 (@DevOps)
  - 运行 checklist.py
  - 灰度发布
  - 监控告警
```

#### 2. Bug 修复流程

```markdown
Step 1: 复现问题
  - 编写失败测试
  - 确认问题范围

Step 2: 根因分析
  - 调试定位
  - 5 Why 分析法

Step 3: 修复实施
  - 最小改动原则
  - 更新相关测试

Step 4: 回归验证
  - 运行全量测试
  - 检查影响范围

Step 5: 经验沉淀
  - 更新 lessons.md
  - 添加防御性测试
```

---

## 📚 技能加载协议

### 选择性读取规则

**DO NOT read ALL files in a skill folder.**

正确方式:
```markdown
1. 读取 `SKILL.md` (INDEX)
2. 根据用户需求读取特定章节
3. 应用相关规则
```

**示例**:
```markdown
用户请求："优化这个函数的性能"

加载顺序:
1. `.qoder/skills/_index.md` (本文件)
2. `.qoder/skills/performance-profiling/SKILL.md`
3. `.qoder/skills/performance-profiling/profiling_techniques.md` (仅性能分析章节)
```

---

## 🔗 参考链接

- `~/.agent/skills/` - 完整技能库（40+ 技能）
- `~/.ai/skills/` - AICodex 技能集
- `.qoder/QODER.md` - 总纲
- `.qoder/architecture.md` - 架构原则
