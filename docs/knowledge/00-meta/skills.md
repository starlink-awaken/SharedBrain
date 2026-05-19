---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Skills 知识汇总

## 文章1: Web Access - Agent 通用联网 Skill
链接: https://zhuanlan.zhihu.com/p/2019429819641808014
核心观点:
- 让 Agent 联网能力提升到极致，10 个子 Agent 同时操作 10 个平台
- 一次性打开 100 个网页，并行操作各平台界面
- 自动在各大社交平台发布内容，无需人为介入
- 自动沉淀站点操作经验，下次访问节省 90% 时间
- 兼容 Claude Code、OpenClaw 等所有支持 skill 的 Agent
- Skill 设计哲学：Agent 策略哲学 + 最小完备工具集 + 必要的事实说明
- 四步浏览循环：定义成功标准 → 选起点验证 → 过程校验 → 对照标准停止
- 工具最小完备集：搜（Search）、看（Fetch/curl）、做（浏览器自动化）
- 子 Agent 分治：把独立子任务分配给子 Agent 并行执行，主 Agent 只接收汇总结果
- 安装命令：帮我安装 web-access skill，仓库地址是 https://github.com/eze-is/web-access

## 文章2: AutoSkill - 让你的 skills 越用越聪明
链接: https://zhuanlan.zhihu.com/p/2017554851911967762
核心观点:
- 将 LLM Agent 交互经验转化为显式、可复用、可维护的技能
- 无需重新训练底层模型即可实现能力持续进化
- 技能表示为标准化 SKILL.md 载体，包含 7 个核心字段
- 双循环机制：技能增强响应生成（复用）+ 技能进化（迭代）
- 混合检索：稠密语义相关性得分 + BM25 词汇匹配得分
- 技能生命周期：经验获取 → 技能提取 → 维护与版本化 → 技能复用
- 版本化技能合并：通过语义融合整合新约束与细节，同步更新版本号
- 案例：中文技能"顶级心理咨询师"、英文技能"professional_text_rewrite"（版本 0.1.34，34 轮迭代）

## 文章3: Anthropic 内部几百个 Skills 使用经验
链接: https://zhuanlan.zhihu.com/p/2018394500960101675
核心观点:
- Skill 是一个文件夹，可放脚本、数据文件、参考代码、模板、数据库
- 九种类型覆盖软件开发全环节：知识、验证、数据、流程、脚手架、代码审查、发布部署、排查诊断、运维
- 写好 Skill 的关键：写 Claude 不知道的东西，聚焦在能把 Claude 从惯性思维里拽出来的信息
- 踩坑清单（Gotchas）是 Skill 里信息密度最高的部分，应从 Claude 反复犯的错误中积累
- 给指令留灵活空间，别写成死板的操作手册
- 有些 Skill 可通过内部存储数据实现记忆功能，如日志文件记录历史
- 给 Claude 现成的代码和函数库，让它把精力花在组合和决策上
- 小团队直接把 Skill 提交到代码仓库，大团队搭建内部插件市场
- 好的 Skill 自然浮现，先放沙盒，用的人多了再搬进市场
- 大多数 Skill 一开始也就几行文字加一条踩坑提醒，慢慢迭代完善

## 文章4: gstack - Y Combinator 总裁的 AI 编程工作流
链接: https://zhuanlan.zhihu.com/p/2017990625505617369
核心观点:
- 上线 6 天拿下 2 万多 Star，给 Claude Code 用的 AI 编程工作流
- Y Combinator 总裁 Garry Tan 开源
- 别让一个 AI 什么都干，给它装上不同人格，每个专精一件事
- gstack 思路：多 Agent 协作，每个 AI 有专业角色
- 作者每天用 AI 写一万行代码、合十几个 PR
- 从工作流差距入手，而不只是模型能力

## 文章5: AutoSkill 详细技术解读
链接: https://zhuanlan.zhihu.com/p/2014503255938450710
核心观点:
- 核心思想：将重复的交互经验作为技能形成的来源，而非仅存储对话片段
- 技能工件（SKILL.md）包含：id、name、description、version、tags、triggers、examples、instructions、files
- 混合检索机制：Rel(qt,s) = λd̂(qt,s) + (1-λ)b̂(qt,s)，结合语义和词汇匹配
- 技能提取仅使用用户查询而非模型响应作为证据
- 技能维护通过相似度阈值决策：add/merge/discard
- WildChat-1M 数据集实验：英文 GPT-3.5 子集 10,243 个对话生成 631 个技能
- 热门标签：Python（98 次）、JavaScript（38 次）、Excel（36 次）
- 系统架构：技能抽象层、管理层、存储检索层、可插拔模型和向量后端
- 支持多 LLM 提供商、OpenAI 兼容反向代理、Python SDK、Web UI
- 部署方案：单服务器、分布式、云端、混合四种架构
