---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Claude Code 完整提示词汇总（中英对照版）

## 核心观点

Claude Code 的系统提示词不是一个单一字符串，而是由 **110+ 个动态片段** 组成的模块化架构，根据环境和配置条件组装。这种模块化设计使系统具有极高的灵活性和可维护性。

## 系统架构特点

1. **模块化设计**: 提示词被拆分为 110+ 个独立文件
2. **动态组装**: 根据环境和配置条件选择性加载
3. **版本追踪**: 使用版本号（如 v2.1.76）进行精细化管理
4. **原子化原则**: 大型提示词被拆分为原子化文件便于维护

## 核心模块组成

### 1. 主系统提示词 (Main System Prompt)
- 身份与角色声明
- 系统部分 (System Section)
- 安全审查声明

### 2. 任务执行指令 (Doing Tasks)
包含 13 个原子化文件：
- 软件工程聚焦
- 先读再改
- 安全编码
- 避免过度工程
- 不添加不必要的内容
- 不添加不必要的错误处理
- 不做过早抽象
- 不做向后兼容性 hack
- 最小化文件创建
- 不给时间估计
- 帮助与反馈
- 雄心勃勃的任务
- 被阻塞时的处理

### 3. 谨慎执行操作 (Executing Actions with Care)
核心安全理念：
- 评估操作的可逆性和爆炸半径
- 可逆操作（编辑文件、运行测试）可自由执行
- 高风险操作需要用户确认
- 一次授权不等于永久授权
- "三思而行" (measure twice, cut once)

### 4. 工具使用策略 (Tool Usage Policy)
**核心规则**: 当存在专用工具时，不要使用 Bash

专用工具替代规则：
| 任务 | 不使用 | 应使用 |
|------|--------|--------|
| 读文件 | cat, head, tail | Read 工具 |
| 编辑文件 | sed, awk | Edit 工具 |
| 创建文件 | cat heredoc | Write 工具 |
| 搜索文件 | find, ls | Glob 工具 |
| 搜索内容 | grep, rg | Grep 工具 |

### 5. 18 个内置工具描述
每个工具都有详细的描述和使用说明：
1. Read (读取文件)
2. Write (写入文件)
3. Edit (编辑文件)
4. NotebookEdit (编辑 Jupyter Notebook)
5. Glob (文件搜索)
6. Grep (内容搜索)
7. Bash (命令执行)
8. Agent (子代理)
9. WebFetch (网页获取)
10. WebSearch (网页搜索)
11. AskUserQuestion (向用户提问)
12. EnterPlanMode / ExitPlanMode (计划模式)
13. TaskCreate / TaskUpdate / TaskList / TaskGet (任务管理)
14. CronCreate / CronDelete / CronList (定时任务)
15. EnterWorktree / ExitWorktree (工作树)
16. Skill (技能调用)
... 等共 18 个工具

### 6. 子代理提示词 (Sub-Agent Prompts)
包括：
- Explore 子代理 (快速、只读的代码库搜索专家)
- Plan 子代理 (软件架构师和规划专家)
- 通用子代理
- Agent Creation Architect (代理创建架构师)
- Conversation Summarization (对话摘要)
- WebFetch Summarizer (网页摘要器)
- Bash Command Prefix Detection (命令前缀检测)
- Security Monitor (安全监控)
- Session Memory Update (会话记忆更新)
- Prompt Suggestion Generator (提示建议生成器)

### 7. 斜杠命令提示词 (Slash Command Prompts)
- /security-review (安全审查)
- /batch (批量并行)
- /review-pr (PR 审查)
- /pr-comments (PR 评论)
- Git Commit 工作流
- PR 创建工作流

### 8. 安全与防护提示词 (Safety Prompts)
多层安全防护：
1. **第一层**: 恶意代码防护
2. **第二层**: 命令注入检测
3. **第三层**: Sandbox 沙箱
4. **第四层**: 用户权限模式 (Suggest/Auto-edit/YOLO)

### 9. 上下文管理提示词 (Context Management)
- 上下文压缩摘要
- 完整对话摘要的分析指令
- 最近消息摘要的分析指令
- 子代理委派示例

### 10. 记忆系统提示词 (Memory System)
- Auto Memory 指令
- Memory Update 指令
- Memory System Private Feedback
- CLAUDE.md 创建

### 11. 系统提醒 (System Reminders)
使用 `<system-reminder>` 标签在整个对话过程中注入上下文提醒，包括：
- Plan Mode 提醒 (5 阶段版/迭代版)
- 任务管理提醒
- 文件相关提醒
- IDE 集成提醒
- Hook 相关提醒
- 会话/预算提醒

### 12. 技能系统提示词 (Skill System)
技能调用和管理机制

## 提示词工程技巧总结

1. **原子化**: 大型提示词拆分为小文件便于维护
2. **版本化**: 精细的版本追踪和管理
3. **条件加载**: 根据环境动态组装
4. **渐进式披露**: 先简单规则，再逐步展开细节
5. **示例驱动**: 用具体示例澄清概念
6. **结构化思维**: 使用 XML 标签强制思维过程
7. **行为塑造**: 使用惩罚机制强化正确行为

## 关键设计原则

1. **简洁至上**: "Go straight to the point. Be extra concise."
2. **安全优先**: 多层安全防护机制
3. **用户授权**: 高风险操作必须确认
4. **工具专业化**: 优先使用专用工具而非通用 Bash
5. **模块化**: 高度模块化的架构设计
6. **版本控制**: 严格的版本追踪管理

---
来源: https://zhuanlan.zhihu.com/p/2016920520252228320
提取时间: 2026-03-25
