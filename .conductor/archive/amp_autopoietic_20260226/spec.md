# 规范: RFC-029 AMP 系统自发生态减负协议 (v1.1 修订版)

## 概述 (Overview)
本任务旨在实施 **AMP (Autopoietic Minimization Protocol)**，通过语义过滤、物理契约和熵增雷达三位一体的架构，使 SharedBrain 具备自动识别并排除系统噪音的能力。这不仅能保护认知带宽，还能确立系统“自我代谢”的架构标准。

## 功能需求 (Functional Requirements)
- **语义环 (Semantic Ring)**:
    - 升级 `synapse.py` 索引引擎，支持 Frontmatter 深度扫描。
    - **忽略逻辑**: 凡包含 `Status: DEPRECATED`、`Type: ARTIFACT` 或 `Memory: EPHEMERAL` 标记的文件自动剔除出知识图谱。
- **物理环 (Physical Ring)**:
    - 在 `.layermap.yaml` 中固化后缀契约规则。
    - **白名单保护**: L0-L2 层级的文件即便符合忽略后缀（如 `.db`, `.log`），也必须强制审计。
    - **自动忽略**: 非核心层的 `*.db-shm`, `*.db-wal`, `*.log`, `*.tmp`, `*.bak`, `*.coverage` 等自动标记为 `ignored`。
- **进化环 (Evolutionary Ring)**:
    - 在 `HealthSubscriber` 中集成 **熵增雷达 (Entropy Radar)**。
    - 监控 `l0_audit.db` 中的 I/O 热点，若某目录 I/O 占比 > 30% 且非核心资产，自动发出治理建议。
- **治理界面**:
    - 实现 `./brain hygiene` 指令，输出详细的 **“系统减负报告”**，包含已过滤路径、节省开销及噪音趋势。

## 非功能需求 (Non-Functional Requirements)
- **跨环一致性**: 确保 `Synapse` 索引与 `L0 Auditor` 审计范围严格对齐。
- **低侵入性**: 自动忽略动作必须可溯源（记录于 `audit_logs`）。
- **性能**: 熵增分析应异步执行，不阻塞系统脉冲心跳。

## 验收标准 (Acceptance Criteria)
- [ ] 标记为 `Status: DEPRECATED` 的文件在 `./brain find` 中不可搜。
- [ ] 根目录产生的 `*.db-wal` 碎屑不再出现在审计日志中。
- [ ] 连续高频修改一个测试文件夹后，`./brain status` 能给出减负建议。
- [ ] `hygiene` 报告能清晰展示“认知带宽”的回收情况。

## 超出范围 (Out of Scope)
- 文件的物理删除逻辑（保留在 V5.3 代谢层处理）。
- 对跨网络节点的分布式噪音识别。
