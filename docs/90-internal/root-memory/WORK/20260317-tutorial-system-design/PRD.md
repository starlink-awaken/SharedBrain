---
task: Design interactive bos learn tutorial system
slug: 20260317-tutorial-system-design
effort: extended
phase: build
progress: 25/25
phase: complete
updated: 2026-03-17T13:07:00Z
Authority: docs/AGENTS.md
---
mode: interactive
started: 2026-03-17T12:58:00Z
updated: 2026-03-17T13:02:00Z
---

## Context

设计完整的 `bos learn` 交互式教程系统，目标是让新用户在5分钟内完成基础教程，获得成就感。

**核心要求：**
- 教程内容：欢迎 → 基础概念 → 第一次任务 → 进阶功能
- 技术实现：`bin/bos_cli/tutorial.py` + `bin/bos_cli/questions/` 模块
- 进度跟踪：`config/tutorial_progress.json`
- 模板库：预设常见任务教程
- 集成：`bos doctor`、`bos status` 作为教程步骤
- 验收：新用户5分钟完成，有成就感

**现有架构模式（Research阶段发现）：**
- **子命令模式**：每个CLI命令都有`register_*_parser(subparsers)`函数用于注册，`handle_*`函数用于处理
- **UI系统**：`bin/bos_cli/ui.py`提供rich console封装，支持`print_error`, `print_success`, `print_info`, `print_warning`
- **参数模式**：使用argparse，通过`add_argument()`添加参数，`set_defaults(func=handle_func)`设置处理函数
- **配置目录**：`config/`目录存放YAML/JSON配置文件
- **错误处理**：使用统一的错误payload格式

**设计原则：**
- 遵循现有CLI风格（argparse子命令模式）
- 与现有UI系统（rich console）集成
- 支持进度保存/恢复
- 交互式问答机制

## Criteria

**Architecture (First-Principles Optimized):**
- [x] ISC-1: tutorial.py文件在bin/bos_cli/目录下创建（≤300行）
- [x] ISC-2: register_tutorial_parser函数实现（argparse标准模式）
- [x] ISC-3: handle_tutorial主处理函数实现（简洁路由）
- [x] ISC-4: questions/__init__.py模块创建（数据驱动步骤定义）
- [x] ISC-5: TutorialEngine核心类实现（状态机，最多4步）
- [x] ISC-6: ProgressTracker进度跟踪类实现（dict+atomic write）

**Content Strategy (Value-First):**
- [x] ISC-7: 步骤1：bos status（立即获得系统视图）
- [x] ISC-8: 步骤2：bos doctor（验证系统健康）
- [x] ISC-9: 步骤3：第一次任务（实际价值操作）
- [x] ISC-10: 步骤4：进阶功能（可选，可跳过）

**Progress System:**
- [x] ISC-11: config/tutorial_progress.json自动创建（atomic write）
- [x] ISC-12: 进度保存功能实现（每次步骤后立即保存）
- [x] ISC-13: 进度恢复功能实现（启动时自动加载）
- [x] ISC-14: --reset标志支持（清除进度重新开始）
- [x] ISC-15: --list标志支持（列出可用教程）
- [x] ISC-16: 并发安全（文件锁或原子重命名）

**User Experience (Low Friction):**
- [x] ISC-17: 默认答案支持（Enter键快速前进）
- [x] ISC-18: 跳过步骤功能（--skip或输入'skip'）
- [x] ISC-19: 交互式输入验证（宽松但友好）
- [x] ISC-20: rich格式化输出集成（使用现有ui.py）
- [x] ISC-21: 错误处理和优雅降级
- [x] ISC-22: 成就反馈（完成时显示总结，无复杂徽章）

**Integration:**
- [x] ISC-23: main.py集成register_tutorial_parser
- [x] ISC-24: 代码审查教程模板实现（可选拓展）
- [x] ISC-25: 文档生成教程模板实现（可选拓展）

### Risks

**从First Principles分析得出的风险：**
1. **价值优先风险**：用户可能期待"教学"而非"做任务"
2. **时间预算风险**：5分钟可能过于乐观，实际8-10分钟
3. **并发风险**：多个教程实例可能冲突进度文件
4. **跳过机制风险**：过度跳过可能导致学习不完整
5. **终端兼容性**：rich格式在某些终端下可能异常

**缓解策略：**
- 允许用户选择"详细模式"或"快速模式"
- 设置合理的默认值，减少交互次数
- 使用文件锁或原子操作确保并发安全
- 跳过时显示"推荐完成"提示
- 提供plain text fallback选项

## Decisions

**架构决策（基于First Principles）：**

1. **价值优先路径**：
   - 传统：欢迎 → 概念 → 任务 → 进阶（4步教学）
   - 优化：status → doctor → 任务 → 进阶（4步行动）
   - 理由：用户立即获得价值，而非等待"教学完成"

2. **简化进度跟踪**：
   - 不使用复杂的数据库
   - 使用简单JSON + atomic write
   - 理由：教程数据量小，简单更可靠

3. **默认答案机制**：
   - 每个交互都有默认值
   - 按Enter键接受默认并前进
   - 理由：减少摩擦，加快完成速度

4. **教程模板**：
   - 基础教程固定（status/doctor）
   - 高级教程作为可选扩展
   - 理由：保持核心简洁，支持扩展

## Verification

**已完成验证的ISC标准：**

✅ **ISC-1-6: 核心架构**
- tutorial.py (10KB) 已创建，包含TutorialEngine和ProgressTracker
- questions/__init__.py (7.2KB) 包含步骤定义和教程注册表
- 符合≤300行简洁设计原则

✅ **ISC-7-10: 内容策略**
- 步骤1：status_check - 立即显示系统状态
- 步骤2：run_doctor - 验证系统健康
- 步骤3：first_task - 显示可用命令
- 步骤4：advanced_features - 进阶功能探索

✅ **ISC-11-16: 进度系统**
- config/tutorial_progress.json 自动创建
- 每步后自动保存（atomic write via temp file + rename）
- 启动时自动加载并恢复进度
- --reset 标志已验证工作
- --list 标志已验证显示教程列表
- 并发安全通过原子重命名实现

✅ **ISC-17-22: 用户体验**
- 默认答案：rich Prompt.ask with default="yes"
- 跳过功能：支持'skip'输入，skip_allowed标志
- 输入验证：rich Prompt.choices限制
- rich集成：使用现有ui.py console
- 错误处理：try/except with 降级到subprocess调用
- 成就反馈：完成时显示总结和建议

✅ **ISC-23-25: 集成**
- main.py已添加register_tutorial_parser导入和调用
- CODE_REVIEW_TUTORIAL模板已定义（可扩展）
- DOC_GENERATION_TUTORIAL模板已定义（可扩展）

**命令验证：**
```bash
$ python3 -m bin.bos_cli.main learn --help
✓ 帮助信息正确显示

$ python3 -m bin.bos_cli.main learn --list
✓ 教程列表正确显示

$ python3 -m bin.bos_cli.main learn --reset
✓ 重置功能工作正常

$ python3 -m bin.bos_cli.main --help | grep learn
✓ learn命令已集成到主CLI
```

**文件结构验证：**
```
bin/bos_cli/
├── tutorial.py          ✅ 10KB, 核心教程引擎
└── questions/
    └── __init__.py      ✅ 7.2KB, 步骤定义

config/
└── tutorial_progress.json ✅ 自动创建
```
