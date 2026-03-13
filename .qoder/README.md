# 🚀 Qoder 最佳实践配置中心

> 融合 ~/.ai (AICodex) 和 ~/.agent (Antigravity Kit) 的精华实践

**版本**: 1.0.0 (Hybrid Fusion)  
**更新时间**: 2026-03-13

---

## 📦 安装完成清单

### ✅ 核心配置文件

| 文件 | 用途 | 状态 |
|------|------|------|
| `.qoder/QODER.md` | 最高法则（总纲） | ✅ 已创建 |
| `.qoder/architecture.md` | 架构四大支柱 | ✅ 已创建 |
| `.qoder/agents/_index.md` | 智能体角色注册表 | ✅ 已创建 |
| `.qoder/skills/_index.md` | 技能路由索引 | ✅ 已创建 |
| `.qoder/context/lessons.md` | 经验教训日志 | ✅ 已创建 |

### ✅ 自动化工具

| 工具 | 位置 | 功能 |
|------|------|------|
| `checklist.py` | `.qoder/scripts/` | 项目质量审计 |
| `security_checklist.py` | `.qoder/skills/vulnerability-scanner/scripts/` | 安全扫描 |

---

## 🎯 快速开始

### 1. 启动序列 (每次会话)

**AI智能体启动时自动执行：**

```markdown
1. Read(.qoder/QODER.md)      - 加载总纲
2. Read(.qoder/architecture.md) - 架构原则
3. Read(AGENTS.md)             - 项目规范
4. 输出：[Codex Loaded] | Persona: {身份} | Status: Ready.
```

### 2. 任务执行流程

```
用户请求
    ↓
请求分类器 (QODER.md Section 📥)
    ↓
智能体路由 (QODER.md Section 🤖)
    ↓
苏格拉底之门 (复杂任务必问)
    ↓
执行工作 (应用对应技能)
    ↓
经验沉淀 (更新 lessons.md)
    ↓
质量检查 (运行 checklist.py)
```

---

## 🛠️ 使用示例

### 示例 1: 新功能开发

```bash
# 1. 需求分析阶段
# AI 自动选择 @Architect 角色
# 输出 trade-off analysis

# 2. 实现阶段
# AI 切换到 @Operator 角色
# 编写代码 + 测试

# 3. 审查阶段
# AI 切换到 @Auditor 角色
python .qoder/scripts/checklist.py . --security-only

# 4. 提交
git commit -m "feat: add user authentication system"
```

### 示例 2: Bug 修复

```bash
# 1. 复现问题
# @Operator 编写失败测试

# 2. 根因分析
# 查阅 lessons.md 避免重复错误

# 3. 修复实施
# 最小改动原则

# 4. 回归验证
python .qoder/scripts/checklist.py .

# 5. 经验沉淀
# 更新 lessons.md
```

### 示例 3: 部署前审计

```bash
# 完整质量门检查
python .qoder/scripts/checklist.py . --url https://your-app.com

# 输出示例:
# ======================================================================
# 📊 CHECKLIST SUMMARY
# ======================================================================
# Total: 9 checks | ✅ 8 passed | ❌ 1 failed
# Duration: 45s
# ======================================================================
# 
# ❌ FAILURES:
#   🟠 P1 - High: Ruff Lint
#     └─ Found 2 linting errors
# 
# ⚠️  WARNING: High priority issues should be fixed before deployment
```

---

## 📋 核心规则速查

### 🔴 TIER 0: 通用规则 (始终激活)

```markdown
✅ 架构即真理 - .qoder/architecture.md 不可违背
✅ 职责分离 - 业务层不依赖框架
✅ 契约驱动 - 跨层调用必须强类型
✅ YAGNI - 拒绝过度设计
✅ 显式优于隐式 - 消除魔法代码
```

### 🔴 TIER 1: 代码规则

```markdown
✅ clean-code - 简洁、自文档化
✅ testing-patterns - AAA 模式，测试优先
✅ lint-and-validate - 提交前必跑
```

### 🔴 TIER 2: 苏格拉底之门

```markdown
复杂任务必问 3 个问题:
1. 目标用户是谁？
2. 解决什么核心问题？
3. 边界情况和约束是什么？
```

---

## 🎭 智能体角色

| 场景 | 角色 | 技能组合 |
|------|------|---------|
| 架构设计 | The Architect | architecture, brainstorming |
| 核心开发 | The Operator | clean-code, testing-patterns |
| 代码审查 | The Auditor | code-review-checklist |
| 前端 UI | Frontend Specialist | frontend-design |
| 后端 API | Backend Specialist | api-patterns |
| 安全审计 | Security Engineer | vulnerability-scanner |
| 性能优化 | Performance Engineer | performance-profiling |
| 智能编排 | Orchestrator | mcp-builder, intelligent-routing |

**响应格式:**
```markdown
🤖 **应用 @[角色名] 的专业知识...**

[专业化响应]
```

---

## 🧪 质量检查命令

### 安全检查 (P0 - 部署前必跑)

```bash
python .qoder/skills/vulnerability-scanner/scripts/security_checklist.py
```

**检查项:**
- 🔴 硬编码凭证
- 🔴 SQL 注入风险
- 🟠 不安全操作 (eval/exec/pickle)
- 🟠 依赖漏洞

### 完整审计 (任务闭环)

```bash
python .qoder/scripts/checklist.py .
```

**执行顺序:**
1. Security (P0)
2. Lint (P1)
3. Schema (P2)
4. Tests (P2)
5. Types (P2)
6. Performance (P2)
7. UX (P3)
8. SEO (P3)

---

## 📚 技能包详情

### 基础包 (Foundation)

**位置**: `~/.agent/skills/`

```markdown
- clean-code/           # 代码简洁性
- testing-patterns/     # 测试金字塔
- lint-and-validate/    # Lint 检查
```

### 安全防护包 (Security)

**位置**: `~/.agent/skills/` + `.qoder/skills/`

```markdown
- vulnerability-scanner/
  └── scripts/
      ├── security_scan.py       # 代码扫描
      └── dependency_analyzer.py # 依赖分析
- red-team-tactics/     # 渗透测试
```

### 性能优化包 (Performance)

**位置**: `~/.agent/skills/`

```markdown
- performance-profiling/
  └── scripts/
      ├── bundle_analyzer.py    # Bundle 分析
      └── lighthouse_audit.py   # Lighthouse
- webapp-testing/       # E2E 测试
```

### 智能编排包 (Orchestration)

**位置**: `~/.agent/skills/`

```markdown
- mcp-builder/          # MCP 服务
- intelligent-routing/  # 动态路由
- parallel-agents/      # 并行执行
```

---

## 🔄 经验反刍协议

### 任务闭环后必须更新

**步骤:**

1. **打开 lessons.md**
   ```bash
   code .qoder/context/lessons.md
   ```

2. **追加新教训**
   ```markdown
   ### 🔴 [领域] 问题标题
   
   - **Anti-Pattern**: [问题描述]
   - **Root Cause**: [根本原因]
   - **Elegant Solution**: [解决方案]
   - **Prevention**: [预防措施]
   ```

3. **运行验证**
   ```bash
   # 如有 context_compiler
   context_compiler --validate
   ```

---

## 🎯 最佳实践来源

### ~/.ai (AICodex) 贡献

```markdown
✅ 架构四大原则
✅ 智能体角色定义
✅ 幻觉防御机制
✅ 3 次熔断协议
✅ 经验教训日志
```

### ~/.agent (Antigravity Kit) 贡献

```markdown
✅ 请求分类器
✅ 智能体路由协议
✅ 苏格拉底之门
✅ 技能包体系 (40+)
✅ 自动化脚本 (12+)
✅ 分层规则 (TIER 0/1/2)
```

---

## ⚙️ 自定义配置

### 添加新技能

1. **在 skills/_index.md 注册**
   ```markdown
   ### 新技能名称
   
   **位置**: `~/.agent/skills/skill-name/`
   
   **用途**: [描述]
   
   **激活时机**: [何时使用]
   ```

2. **创建 SKILL.md**
   ```markdown
   ---
   updated_at: 2026-03-13
   tags: [skill-name, category]
   ---
   
   # 技能名称
   
   TL;DR: [一句话摘要]
   
   ## 核心规则
   ...
   ```

### 添加新智能体

1. **在 agents/_index.md 注册**
   ```markdown
   ### New Specialist (新专家)
   
   **触发场景**: [何时激活]
   
   **专业约束**: [特殊规则]
   
   **技能组合**: [skills]
   ```

---

## 🐛 故障排查

### 问题：智能体未正确路由

**症状**: AI 没有应用专业角色的规则

**解决**:
1. 确认已在请求开头声明角色
2. 检查是否正确读取 agents/_index.md
3. 手动指定："请以 @[角色名] 的身份回答"

### 问题：技能未正确加载

**症状**: AI 没有应用技能规则

**解决**:
1. 确认已读取 skills/_index.md
2. 检查是否需要读取具体技能章节
3. 使用选择性读取，不要枚举整个目录

### 问题：checklist.py 失败

**症状**: 工具找不到或报错

**解决**:
```bash
# 安装依赖
pip install ruff pytest pip-audit

# 检查 Python 路径
which python3

# 赋予执行权限
chmod +x .qoder/scripts/checklist.py
```

---

## 📊 效果对比

### 使用前 vs 使用后

| 维度 | 使用前 | 使用后 |
|------|--------|--------|
| 代码质量 | 依赖个人习惯 | 统一标准，自动检查 |
| 安全性 | 事后补救 | 部署前必检 |
| 架构一致性 | 容易偏离 | 自动对齐 |
| 经验复用 | 重复踩坑 | 免疫系统积累 |
| 智能体协作 | 角色混乱 | 清晰路由 |

---

## 🔗 参考链接

### 内部文档

- `.qoder/QODER.md` - 总纲
- `.qoder/architecture.md` - 架构原则
- `.qoder/agents/_index.md` - 角色定义
- `.qoder/skills/_index.md` - 技能索引
- `.qoder/context/lessons.md` - 经验教训

### 外部资源

- `~/.ai/` - AICodex 原始配置
- `~/.agent/` - Antigravity Kit 完整库
- `SOUL.md` - 系统宪法
- `docs/20-architecture/` - 架构深潜

---

## 📝 维护记录

| 日期 | 变更 | 版本 |
|------|------|------|
| 2026-03-13 | 初始版本 - 混合融合 | 1.0.0 |

---

**下一步行动**:

1. ✅ 配置完成
2. 🎯 开始使用 `.qoder/QODER.md` 作为日常参考
3. 🎯 运行第一次 `checklist.py` 审计
4. 🎯 在下次任务闭环时更新 `lessons.md`

**祝使用愉快！** 🚀
