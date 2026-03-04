# 实施计划 (Implementation Plan): SharedBrain B-OS 战略迭代与全域演进实装

## Phase 1: 物理层大扫除 (Physical Layer Hardening) [checkpoint: 3c93760]
- [x] Task: 建立物理 SSOT 链接 [afd94fc]
    - [x] 编写 `fix_ssot_links.sh` 自动替换 L0-Genome 文件
    - [x] 验证 `rule_validator.py` 在软链接下的兼容性
- [x] Task: 整合功能域命名空间 [5be6e4e]
    - [x] 备份所有 `D_` 和 `D-` 目录
    - [x] 执行合并操作并物理删除 `D_` 目录
    - [x] 建立 Python 兼容的 `D_` 软链接并验证引用兼容性
- [x] Task: 启用 SQLite WAL 模式 [3d47392]
    - [x] 重构 `BaseMembrane` 的连接管理逻辑
    - [x] 编写混沌测试用例模拟数据库并发写入
- [x] Task: Conductor - User Manual Verification 'Phase 1: 物理层大扫除' (Protocol in workflow.md)

## Phase 2: 协作与寻址闭环 (Synergy & Routing Closure) [checkpoint: 55749d5]
- [x] Task: 实现 BOSUri 对象与解析器 [179274e]
    - [x] 定义 Pydantic 模型 `BOSUri`
    - [x] 替换 `URIRouter` 与 `ExecutionCoordinator` 的解析逻辑
- [x] Task: 开发 Structural Merger 器官 [8d77613]
    - [x] 实现 `D-Execution/organs/structural_merger.py`
    - [x] 在 `WorkspaceSandbox.exit()` 流程中插入合并逻辑
- [x] Task: 集成 @Devil 审计网关 [cfe66d2]
    - [x] 在 Symphony 协议配置中注入 `@Devil` 逻辑
    - [x] 编写测试模拟拒绝不合规的合并请求
- [x] Task: Conductor - User Manual Verification 'Phase 2: 协作与寻址闭环' (Protocol in workflow.md)

## Phase 3: 韧性神经与治理蒸馏 (Resilience & Law Distillation) [checkpoint: c7ae6df]
- [x] Task: 实装持久化角色状态 [1f6615e]
    - [x] 实现 `SQLiteRoleRuntimeStateStorage`
    - [x] 编写“Daemon 崩溃重启”混沌测试确保任务恢复
- [x] Task: 法律蒸馏与重组 [55749d5]
    - [x] 创建五个核心域协议模板
    - [x] 使用物理归档逻辑将 180+ 规则归并入主协议索引
- [x] Task: 审计性能优化 [cfe66d2]
    - [x] 实现规则前缀树 (Trie) 或哈希缓存以优化匹配性能
- [x] Task: Conductor - User Manual Verification 'Phase 3: 韧性神经与治理蒸馏' (Protocol in workflow.md)

## Phase 4: 全域演进原型 (Future Fractal Prototype) [checkpoint: 75e82e7]
- [x] Task: 全域寻址原型 (DHT Routing) [5168d9f]
    - [x] 实现基于 SQLite 共享注册表的分布式发现原型
    - [x] 验证多节点服务注册与寻址逻辑
- [x] Task: 技能提取闭环实装 [5168d9f]
    - [x] 连通 `D-Execution` 与 `D-Genesis` 的 DNA 回馈回路
    - [x] 实装 `SkillExtractor` 并通过集成测试验证闭环
- [x] Task: Conductor - User Manual Verification 'Phase 4: 全域演进原型' (Protocol in workflow.md)