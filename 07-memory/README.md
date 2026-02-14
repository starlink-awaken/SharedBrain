# 🧠 Memories — 系统记忆存储

**Last Updated**: 2026-02-12
**Maintainer**: @Keeper (Post-Genesis) / @Worker-Kiro (Pre-Genesis)

---

## 目录结构

| 目录 | 说明 | 写入者 |
|:---|:---|:---|
| `STATE/` | 系统实时状态快照 | 所有 Agent（完成任务后更新） |
| [`Feedback/`](Feedback/) | 任务生命周期反馈 (PICKUP/PROGRESS/DELIVERY) | 执行任务的 Agent |
| [`Knowledge/`](Knowledge/README.md) | 结构化知识沉淀 | @Sage / Protocol D |
| [`Learnings/`](Learnings/README.md) | 经验教训和模式 | @Keeper / Protocol C |
| [`Log/`](Log/) | 会话日志和事件记录 | @Keeper |
| [`Dialectic/`](Dialectic/README.md) | 辩证思考记录 | @Sage |
| [`Ideas/`](Ideas/README.md) | 创意和灵感捕获 | 任何 Agent |
| [`Trials/`](Trials/) | 试验记录 | @Devil / @Builder |

## 关键文件

| 文件 | 说明 | 优先级 |
|:---|:---|:---|
| `STATE/pre_genesis_state.md` | Pre-Genesis 阶段系统状态 | P0 |
| `Feedback/` | 任务反馈文件 (Soul Interface §10) | P1 |
| `Knowledge/` | 调研报告和知识沉淀 | P3 |

## 写入规则

> 详细规范见 `Standards/MemoryManagement.md`

1. 所有 Agent 完成任务后必须更新 `STATE/pre_genesis_state.md`
2. 任务反馈文件命名: `{TaskID}_{AgentID}_{ReportType}.md` (见 Soul Interface §10.3)
3. 知识文件命名: `{主题}_{日期}.md` 或描述性名称
4. 不要在 `Memories/` 根目录放散文件，归入对应子目录
5. 所有 M1/M2 文件应包含元数据头（见 MemoryManagement §3.3）

---

*索引义务：新增子目录时必须更新本文件。*
