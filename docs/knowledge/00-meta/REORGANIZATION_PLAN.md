---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Knowledge 目录重组方案

## 当前问题

1. **按来源分类** (zhihu/github/wechat) 不利于查找
2. **分类层级不一致** (有的有子目录，有的没有)
3. **命名不规范** (有的用中文，有的用英文)
4. **文件散落** (根目录有多篇散落的 .md 文件)

## 新分类体系

按**技术主题**而非**来源**重新分类：

```
docs/docs/knowledge/
├── 00-meta/              # 元数据和索引
│   ├── README.md         # 知识库说明
│   ├── INDEX.md          # 总索引
│   └── REPORT.md         # 收集报告
│
├── 01-agent/             # Agent 框架与编排
│   ├── frameworks/       # 框架设计 (微软、字节、Trae等)
│   ├── orchestration/    # 编排模式 (Supervisor、Pipeline、Swarm)
│   └── practices/        # 实践案例
│
├── 02-skills/            # Skills 系统
│   ├── theory/           # 理论基础 (本质、Anthropic实践、AutoSkill)
│   ├── practice/         # 实践指南
│   └── projects/         # 开源项目 (PUA、Unified-Workflow-Hub)
│
├── 03-harness/           # Harness 工程
│   ├── theory/           # 理论方法 (本质、三种模式)
│   ├── patterns/         # 设计模式 (长运行、AutoHarness)
│   ├── implementation/   # 实践案例 (OpenDev、MiroFlow)
│   └── systems/          # 系统 (Self-RAG)
│
├── 04-memory/            # Memory 系统
│   ├── architecture/     # 系统架构 (四层架构)
│   ├── implementations/  # 实现方案 (Hindsight、A-Mem、Google Always-On)
│   └── rag/              # RAG 相关 (QMD)
│
├── 05-context/           # Context 工程
│   ├── compression/      # 压缩技术 (90%成本降低、LLMLingua)
│   ├── engineering/      # 工程方法 (Agent Harness)
│   └── systems/          # 系统 (OpenHands、OpenViking)
│
├── 06-models/            # 模型与深度学习
│   ├── llm/              # 大语言模型
│   ├── neuro-symbolic/   # 神经符号 (vs VLA)
│   ├── training/         # 训练方法 (MIT NCA)
│   └── comparison/       # 模型对比
│
├── 07-tools/             # 工具与 CLI
│   ├── cli/              # CLI工具 (CLI Anything、Codex)
│   ├── integration/      # 集成方案 (微信、CC Connect)
│   └── automation/       # 自动化 (编程代理扩展)
│
├── 08-evaluation/        # 评估与测试
│   ├── frameworks/       # 评估框架 (Builtins)
│   └── accuracy/         # 准确性 (ASMR 99%)
│
├── 09-evolution/         # 进化与学习
│   ├── self-evolving/    # 自进化 (AutoResearch、MetaClaw)
│   └── meta-learning/    # 元学习
│
├── 10-production/        # 生产系统
│   ├── novel/            # 小说生产 (InkoS)
│   ├── growth/           # 增长平台 (Intent-Driven)
│   └── infrastructure/   # 基础设施 (概率执行)
│
├── 11-research/          # 研究论文
│   └── papers/           # 论文解读
│
└── 12-trends/            # 趋势与动态
    ├── github/           # GitHub趋势
    └── subscription/     # 订阅方案
```

## 执行步骤

1. 创建新目录结构
2. 分析并移动文件到新位置
3. 统一命名规范
4. 更新索引文件
5. 清理旧目录

## 命名规范

- **目录**: 小写英文，用连字符 `-` 连接
- **文件**: 小写英文，用下划线 `_` 连接
- **格式**: `{主题}_{子主题}_{具体内容}.md`

---

**创建时间**: 2026-03-25
**状态**: 待执行
