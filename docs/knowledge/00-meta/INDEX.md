---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# SharedBrain 知识库索引

最后更新：2026-03-25

## 统计概览

| 分类 | 文章数 | 状态 |
|------|--------|------|
| **Zhihu** | 77+ | ✅ 完成 |
| - Agent | 10+ | ✅ |
| - Skills | 4 | ✅ |
| - Harness | 11+ | ✅ |
| - Memory | 8 | ✅ |
| - Context | 5+ | ✅ |
| - Model | 4+ | ✅ |
| - Deep | 6+ | ✅ |
| - Trending | 8+ | ✅ |
| - Plugin | 6+ | ✅ |
| - Prompt | 6+ | ✅ |
| - Meta | 4+ | ✅ |
| - CLI | 4+ | ✅ |
| - Claw | 4+ | ✅ |
| **GitHub** | 2 | ✅ 完成 |
| - Skills | 2 | ✅ |
| **WeChat** | 14+ | ✅ 完成 |
| - Agent | 8 | ✅ |
| - Harness | 4+ | ✅ |
| - Token | 2+ | ✅ |
| - Deep | 2+ | ✅ |
| **总计** | **93+** | ✅ |

## 知识分类

### Zhihu 知识库 (/zhihu/)

#### Agent 分类 (/zhihu/agent/)
AI Agent 相关技术、架构和实践

- **Agent 编排与协作**
- **多智能体系统**
- **Agent 工程实践**
- **Agent 设计模式**

#### Skills 分类 (/zhihu/skills/)
AI Skills 系统设计和最佳实践

- `skills_essence_anthropic.md` - Anthropic Skills 本质解读
- `autoskill_lifelong_learning.md` - AutoSkill 终身学习系统
- `anthropic_skills_practice.md` - Anthropic 内部 Skills 实践
- `web_access_skill.md` - Web Access Skill 联网能力增强

#### Harness 分类 (/zhihu/harness/)
Harness Engineering 理论与实践

- `openai_harness_three_patterns.md` - OpenAI Harness 三种历史模式
- `long_running_harness_design.md` - Anthropic 长运行 Harness 设计
- `autoharness_paper_review.md` - AutoHarness 论文解读
- `self_rag_system.md` - Self-RAG 系统架构
- `opendev_cli_agent.md` - OpenDev CLI Agent 概述
- `miromind_miroflow_framework.md` - MiroFlow V1.7 框架
- `harness_engineering_essence.md` - Harness 工程化核心理论与实践
- 其他架构设计文章

#### Memory 分类 (/zhihu/memory/)
记忆系统和知识管理

- **RAG 系统**
- **向量数据库**
- **知识图谱**
- **长期记忆**

#### Context 分类 (/zhihu/context/)
上下文管理和压缩

- **Context 压缩**
- **信息检索**
- **上下文优化**

#### Model 分类 (/zhihu/model/)
大语言模型技术

- **模型架构**
- **训练方法**
- **推理优化**

#### Deep 分类 (/zhihu/deep/)
深度学习和 AI 基础

- **深度学习理论**
- **神经网络**
- **AI 基础知识**

#### Trending 分类 (/zhihu/trending/)
AI 趋势和前沿

- **行业动态**
- **技术趋势**
- **新产品发布**

#### Plugin 分类 (/zhihu/plugin/)
插件和扩展系统

- **MCP 协议**
- **插件架构**
- **扩展开发**

#### Prompt 分类 (/zhihu/prompt/)
提示词工程

- **Prompt 设计**
- **最佳实践**
- **模式库**

#### Meta 分类 (/zhihu/meta/)
元认知和方法论

- **AI 方法论**
- **系统思维**
- **学习框架**

#### CLI 分类 (/zhihu/cli/)
命令行工具

- **CLI 设计**
- **工具链**
- **自动化**

#### Claw 分类 (/zhihu/claw/)
OpenClaw 相关

- **OpenClaw 架构**
- **AgentSkills 标准**
- **工具集成**

### GitHub 知识库 (/github/)

#### Skills 分类 (/github/skills/)
开源 Skills 项目

- `pua.md` - PUA Skill：用企业 PUA 话术逼迫 AI 不遗余力
- `unified-workflow-hub.md` - Unified-Workflow-Hub：统一工作流中心

### WeChat 知识库 (/wechat/)

#### Agent 分类 (/wechat/agent/)
微信 AI Agent 文章 (8篇)

#### Harness 分类 (/wechat/harness/)
微信 Harness Engineering 文章

#### Token 分类 (/wechat/token/)
Token 效率优化

#### Deep 分类 (/wechat/deep/)
深度学习文章

#### Ontology 分类 (/wechat/ontology/)
本体论和知识表示

## 核心主题

### 1. Skills 系统

**核心概念**：
- Skills 是可迭代、可组合、可维护的能力沉淀
- Anthropic 内部有几百个 Skills 在日常运转
- Skill 不只是 Markdown 文件，而是完整的工具箱

**关键文章**：
- `skills_essence_anthropic.md` - Skills 本质解读
- `anthropic_skills_practice.md` - Anthropic 内部实践
- `autoskill_lifelong_learning.md` - 终身学习系统
- `pua.md` - PUA Skill 实战案例
- `unified-workflow-hub.md` - 统一工作流中心

### 2. Harness Engineering

**核心概念**：
- 通过护栏、反馈循环、生命周期工具为 AI Agent 构建完整运行环境
- 把 Agent 的每一次失败当作工程问题去永久解决
- 三大支柱：上下文工程、架构约束、垃圾回收

**关键文章**：
- `harness_engineering_essence.md` - 核心理论与实践
- `openai_harness_three_patterns.md` - OpenAI 三种模式
- `long_running_harness_design.md` - Anthropic 设计模式
- `autoharness_paper_review.md` - AutoHarness 论文

### 3. AI Agent 架构

**核心概念**：
- 多智能体协作
- Agent 编排与调度
- 自主执行与验证

**关键文章**：
- Zhihu Agent 分类文章 (10+篇)
- WeChat Agent 分类文章 (8篇)
- `opendev_cli_agent.md` - OpenDev CLI Agent

### 4. 记忆与知识管理

**核心概念**：
- RAG 系统
- 向量数据库
- 知识图谱
- 长期记忆

**关键文章**：
- Zhihu Memory 分类文章 (8篇)
- `self_rag_system.md` - Self-RAG 系统

## 使用指南

### 按主题查找

1. **Skills 开发** → 查看 `/zhihu/skills/` 和 `/github/skills/`
2. **Harness 工程** → 查看 `/zhihu/harness/` 和 `/wechat/harness/`
3. **Agent 设计** → 查看 `/zhihu/agent/` 和 `/wechat/agent/`
4. **记忆系统** → 查看 `/zhihu/memory/`
5. **Prompt 工程** → 查看 `/zhihu/prompt/`

### 按来源查找

- **知乎深度文章** → `/zhihu/`
- **GitHub 开源项目** → `/github/`
- **微信公众号文章** → `/wechat/`

### 相关文章推荐

**阅读 Skills 系统，建议顺序**：
1. `skills_essence_anthropic.md` - 理解本质
2. `anthropic_skills_practice.md` - 学习实践
3. `autoskill_lifelong_learning.md` - 了解进化
4. `web_access_skill.md` - 查看案例
5. `pua.md` - 研究实战
6. `unified-workflow-hub.md` - 统一框架

**学习 Harness Engineering，建议顺序**：
1. `harness_engineering_essence.md` - 核心理论
2. `openai_harness_three_patterns.md` - 历史演进
3. `long_running_harness_design.md` - 设计模式
4. `autoharness_paper_review.md` - 学术研究

## 更新日志

### 2026-03-25
- ✅ 完成 Zhihu 全部分类文章收集 (77+篇)
- ✅ 完成 GitHub Skills 项目收集 (2个)
- ✅ 完成 WeChat 文章收集 (14+篇)
- ✅ 创建知识索引
- 📝 总计 93+ 篇知识文件

---

**维护者**: SharedBrain AI
**许可证**: 知识共享
**最后更新**: 2026-03-25
