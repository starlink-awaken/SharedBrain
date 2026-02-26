---
Type: Standard
Status: ACTIVE
Version: 1.1
Owner: '@Board'
Created: '2026-02-15'
Updated: '2026-02-26'
Layer: L2
---

# 🧹 SharedBrain System Hygiene Standard (AMP v1.1)

## 1. 概述 (Overview)
根据 **RFC-029: AMP 系统自发生态减负协议**，系统必须具备识别并自动排除“代谢废物”的能力。本标准定义了如何通过语义、物理与进化三环协同，维持系统认知带宽的纯净。

## 2. 语义过滤规范 (Semantic Ring)
任何文件可通过 Frontmatter 声明其“记忆生命周期”：
- **`Status: DEPRECATED`**: 已过时资产，Synapse 应立即停止索引。
- **`Type: ARTIFACT`**: 工具生成的中间产物，不进入知识图谱。
- **`Memory: EPHEMERAL`**: 瞬时意识，仅在当前会话有效，随代谢过程自动遗忘。

## 3. 物理契约规范 (Physical Ring)
基于文件后缀的自动忽略规则（针对非核心层级 L3-L4）：
- **数据库辅助文件**: `.db-shm`, `.db-wal`, `.sql.bak`。
- **运行环境碎屑**: `.log`, `.tmp`, `.coverage`, `.pyc`, `.DS_Store`。
- **例外规则**: 显式定义在 L0-L2 白名单中的文件不受后缀契约限制。

## 4. 进化降噪规范 (Evolutionary Ring)
- **熵增侦测**: 系统心跳每 10 次脉冲启动一次 `EntropyRadar`。
- **治理建议**: 凡 I/O 频率占比 > 30% 且不含结构化知识的目录，系统必须主动发出 `hygiene_suggestion` 提醒用户或 Agent。

## 5. 治理操作指令
- **`./brain hygiene`**: 生成全系统“减负报告”，对比已优化与现存噪音。
- **`./brain metabolize`**: 强制执行一次全域记忆清理与特质蒸馏。

---
*Status: MANDATORY | Compliance: ENFORCED BY AMP SERVICE*
