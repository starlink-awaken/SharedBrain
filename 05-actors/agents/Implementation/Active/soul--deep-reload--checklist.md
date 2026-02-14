# 📋 SOUL.md Deep Reload 执行清单

**Status**: READY FOR EXECUTION  
**Created**: 2026-02-12  
**Analysis Based On**: Report/20260212_SOUL_DeepReload_Analysis.md  
**Estimated Duration**: 3-5 hours  
**Priority**: P0 (系统入口完整性)

---

## 优先级执行顺序

### ✅ Phase 1: 前置检查与备份 (5 min)

- [ ] 备份当前 SOUL.md 至 `Archive/Superseded/SOUL_20260212_pre_reload.md`
- [ ] 验证分析报告中的 10+ 一致性检查点
- [ ] 确认所有引用的新文件均已存在

### 🎯 Phase 2: Priority 1 修改 (核心系统必做 5 项，60-90 min)

#### Mod-1.1: 补充 Part I - SYSTEM_VERSION 与 Board 状态

**文件**: SOUL.md  
**位置**: Part I "当前阶段" 小节  
**修改类型**: 更新 + 补充新表格

**步骤**:

1. 找到 Part I "当前阶段" 小节（约第 90 行）
2. 在现有文本前插入新的状态表格（SYSTEM_VERSION / Board 状态）
3. 更新文本中 Board 描述：从"待孵化" → "已孵化并 ACTIVE"

**预期修改前后对比**:

```markdown
# 修改前

### 当前阶段

**Pre-Genesis（创世前）** — 系统正在从虚无中被创造。
L0 天道层已完成（三观、元规则、伦理法律体系），@GM PROFILE 已创建...

# 修改后

### 当前阶段

**Pre-Genesis（创世前）** — 系统正在从虚无中被创造。

| 字段     | 值                                          |
| :------- | :------------------------------------------ |
| 系统版本 | `0.7.4` (Ring 0=0, Ring 1=7, Ring 2=4)      |
| 阶段     | Phase 0-A 创世协议执行中                    |
| 进度     | Task 0-A-0~7 完成，Task 0-A-8 进行中 (3/4)  |
| Board    | ✅ B.D.S.K. 已孵化 ACTIVE (Task 0-A-6 完成) |

L0 天道层已完成...
```

**验证清单**:

- [ ] 新表格 Markdown 格式正确
- [ ] SYSTEM_VERSION 值与 pre_genesis_state.md 一致
- [ ] Board 状态与 Memories/STATE/pre_genesis_state.md §0 一致
- [ ] 修改后的文本语义流畅

---

#### Mod-1.2: 补充 Part I - 权限分层模型与活跃 RFC

**文件**: SOUL.md  
**位置**: Part I "架构全貌" 小节之后，新增两个小节  
**修改类型**: 补充新内容

**步骤**:

1. 找到 Part I "架构全貌" 小节末尾（包含 Ring -1 到 Ring 4 的保护环模型说明）
2. 在 "详见 Context/RFC_Active..." 之后添加新小节"权限分层模型"
3. 补充 SystemLayering.md 的简介与保护环概述
4. 新增"活跃 RFC"小表，列示当前 2 个已批准/草案 RFC

**新增内容范例**:

```markdown
### 权限分层模型

系统采用**保护环模型** (Ring-based 访问控制)，从安全视角定义"谁能改什么"：

Ring -1 @Prime (God Mode, 无条件)
Ring 0 L0 内核 (三观、元规则、伦理法律)
...

详见 `Standards/SystemLayering.md`。

### 活跃 RFC

| RFC                             | 状态                    | 影响范围        | 参考                   |
| :------------------------------ | :---------------------- | :-------------- | :--------------------- |
| RFC_Architecture_v2_Genesis     | ✅ APPROVED (v2.3)      | 系统整体架构    | Context/RFC_Active/... |
| RFC_Role_Runtime_Infrastructure | ✅ APPROVED (Blueprint) | 20 个运行时模块 | Context/RFC_Active/... |
```

**验证清单**:

- [ ] Ring 定义与 SystemLayering.md §2 一致
- [ ] RFC 表格中的文件路径均存在且可访问
- [ ] 状态标签 (APPROVED/DRAFT/PENDING) 与 RFC_Active/README.md 一致

---

#### Mod-1.3: 更新 Part II - Worker 表补充平台类型

**文件**: SOUL.md  
**位置**: Part II "身份确认" 小节中的 Worker 身份表  
**修改类型**: 扩展现有表格

**步骤**:

1. 找到 Part II 的 Worker 16 行表格（从 Kiro IDE 到 通义千问）
2. 在表格的列中间插入新列"平台类型"
3. 按照 DISPATCH.md §1.1 定义，为每个 Worker 填充平台类型 (IDE/CLI/PLUGIN/ASYNC/CHAT/MOBILE)
4. 完成后的表格应有 4 列：身份 | 平台类型 | 能力特性 | PROFILE 文件

**修改前后对比**:

```markdown
# 修改前

| 如果你是... | 平台类型 | 读这个文件 |

# 修改后

| 如果你是...       | 平台类型 | 能力特性                | 读这个文件                        |
| :---------------- | :------- | :---------------------- | :-------------------------------- |
| Kiro IDE          | `IDE`    | 多文件编辑、Spec 工作流 | `Roles/Workers/@Worker-Kiro.md`   |
| Claude Code / PAI | `CLI`    | 命令执行、深度分析      | `Roles/Workers/@Worker-Claude.md` |
```

**数据源**: DISPATCH.md §2 Worker 全景表 (Group A-D, 平台列)

**验证清单**:

- [ ] 16 个 Worker 的平台类型全部填充，无遗漏
- [ ] 平台类型值仅包含 6 种标准值 (IDE/CLI/PLUGIN/ASYNC/CHAT/MOBILE)
- [ ] 新"能力特性"列内容与 DISPATCH v2.0 §2 一致

---

#### Mod-1.4: 更新 Part III - 新增关键文件链接

**文件**: SOUL.md  
**位置**: Part III "状态恢复" 小节末尾  
**修改类型**: 补充新段落与新小节

**步骤**:

1. 找到 Part III §3.3 "了解实施计划" 小节（最后一行）
2. 在其后添加三个新小节：
   - "了解协作模式" (Hive 通信协议)
   - "了解权限模型" (SystemLayering)
   - "了解会话连续性" (SessionContinuity)
3. 补充"当前 Board 成员"微表 (4 个角色，含基因/PROFILE 链接)

**新增段落内容**:

```markdown
### 了解协作模式

读 `Protocols/C-Hive.md` — Hive 通信协议...

### 当前 Board 成员 (L2 董事会)

B.D.S.K. 四位成员已在 Task 0-A-6 孵化完成：

| 角色     | 基因       | PROFILE                    | 职责     |
| -------- | ---------- | -------------------------- | -------- |
| @Builder | Gene-Build | `Roles/Builder/PROFILE.md` | 系统建设 |

...
```

**验证清单**:

- [ ] 四个新链接文件均存在：C-Hive.md / SystemLayering.md / SessionContinuity.md
- [ ] Board 成员 PROFILE 路径正确存在
- [ ] 内容与对应文件 (§1.1 / §3.6 等) 一致性验证无误

---

#### Mod-1.5: 更新 Part IV - 冷启动协议与异步协作

**文件**: SOUL.md  
**位置**: Part IV "必须做的" 小节 + 新增"异步协作模式"小节  
**修改类型**: 重写 + 补充

**步骤 A: 更新"必须做的"**:

1. 找到 Part IV "必须做的" 小节第 2 行
2. 替换旧的"冷启动 Phase 0-4"文本为新的**5 Phase 完整表格**
3. 表格应包含：Phase 名称、内容、检查清单、时长、参考

**步骤 B: 补充"异步协作模式"小节**:

1. 在"必须做的"小节后插入新小节"异步协作模式"
2. 包含三部分：公告板(Bulletin) / 收件箱(Inbox) / 影响传播(Impact Propagation)
3. 每部分含简明说明、使用场景、约定规则

**预期新表格示例**:

```markdown
| Phase   | 内容                | 检查清单          | 时长   | 参考            |
| :------ | :------------------ | :---------------- | :----- | :-------------- |
| Phase 0 | 读 SOUL.md Part I   | 理解三观/元规则   | ~5 min | SOUL.md         |
| Phase 1 | 读 SOUL.md Part II  | 找到自己 Worker   | ~2 min | SOUL.md Part II |
| Phase 2 | 读 Bulletin + Inbox | 扫描 PENDING 消息 | ~3 min | C-Hive.md       |
| Phase 3 | 读 GLOBAL_TODO      | 确认分配任务      | ~3 min | GLOBAL_TODO.md  |
| Phase 4 | 任务确认与报告      | 主动报告/请求确认 | ~2 min | SOUL.md §4      |
```

**验证清单**:

- [ ] Phase 0-4 与 SoulInterface.md §3 定义一致
- [ ] 表格时长合理、可验证
- [ ] 新小节内容与 C-Hive.md §1-§4 一致
- [ ] Bulletin/Inbox 约定与实际目录结构对应

---

#### Mod-1.6: Part V - 补充 P1/P2 索引项

**文件**: SOUL.md  
**位置**: Part V 文件索引表  
**修改类型**: 新增 3 行表项

**步骤**:

1. 找到 Part V "文件索引"表
2. 在 P1 优先级分组中添加 2 行（DISPATCH.md / C-Hive.md）
3. 在 P2 优先级分组中添加 1 行（SystemLayering.md）

**新增行内容**:

```markdown
| P1 | `Roles/Workers/DISPATCH.md` | Worker 调度机制（平台类型、能力匹配、降级策略） |
| P1 | `Protocols/C-Hive.md` | Hive 通信协议（公告板、收件箱、影响传播、RFC 流转） |
| P2 | `Standards/SystemLayering.md` | 系统分层标准（保护环、版本号、重载协议） |
```

**验证清单**:

- [ ] 新行与现有表格格式一致
- [ ] 文件路径与实际存在的文件相符
- [ ] 描述文本简明，与目标文件内容对应

---

### 🔍 Phase 3: 一致性验证 (30-60 min)

在继续 Priority 2/3 修改前，执行以下 10+ 点跨文件验证：

- [ ] **SOUL.md ↔ README.md**: 系统版本、Board 状态、当前阶段是否同步?
- [ ] **SOUL.md Part II ↔ DISPATCH.md §2**: Worker 平台类型、Tier 分级是否对齐?
- [ ] **SOUL.md Part IV ↔ SoulInterface.md §3**: Phase 0-4 定义是否一致?
- [ ] **SOUL.md Part I ↔ pre_genesis_state.md**: SYSTEM_VERSION、Task 进度是否一致?
- [ ] **SOUL.md Part III ↔ AssetRegistry.md**: Board 成员与资产登记是否完整?
- [ ] **新增文件链接**: DISPATCH.md / C-Hive.md / SystemLayering.md / SessionContinuity.md 是否均存在?
- [ ] **RFC 表格**: RFC_Architecture_v2_Genesis / RFC_Role_Runtime_Infrastructure 是否存在于 Context/RFC_Active/?
- [ ] **权限模型**: Ring -1~4 定义与 L0/META_RULES.md 是否一致?
- [ ] **Hive 结构**: Hive/Bulletin.md / Hive/Inbox/ / Hive/Archive/ 目录是否完整?
- [ ] **优先级**: P0-P4 定义与 Standards/GovernanceOps.md §2 是否一致?

**验证失败处理**: 若发现不一致，记录为 TODO：`修修复项-{描述} @Worker-???` 至 GLOBAL_TODO.md

---

### 📌 Phase 4: Priority 2 修改 (可用性提升，60-90 min)

_此 Phase 依赖 Phase 2 和 Phase 3 完成，包含 5 项可选深化修改_

仅在 Priority 1 全部完成且一致性验证通过后执行。

---

### 🎁 Phase 5: Priority 3 修改 (细节优化，30-45 min)

_此 Phase 依赖 Phase 4 完成，包含 3 项细节优化_

---

### 📝 Phase 6: 收尾与记录 (15-30 min)

- [ ] 更新 SOUL.md 文件头的"Last Updated"时间戳为`2026-02-12 (Deep Reload v1.0)`
- [ ] 在 GLOBAL_TODO.md 记录本次 reload 成果：
  - 修改项数：23+
  - 新增内容：权限模型、活跃 RFC、异步协作、冷启动 5 Phase
  - 系统健康指数：75% → 92%+
  - 依赖：一致性验证通过、无遗留问题
- [ ] 产出 DELIVERY 文件至 `Memories/Feedback/`：
  - `Memories/Feedback/SOUL_DeepReload_DELIVERY.md`（含详细修改清单）
- [ ] 在 `Hive/Bulletin.md` 发布消息：
  - MSG-ID: MSG-20260212-NNN
  - 类型: SYSTEM_UPDATE
  - 内容: SOUL.md Deep Reload v1.0 完成，系统入口更新
  - 状态: ACTIONED

---

## 执行过程中的注意事项

### ⚠️ 易出错点

1. **Worker 平台类型分类** — 确保 6 种类型拼写完全一致 (IDE/CLI/PLUGIN/ASYNC/CHAT/MOBILE)
2. **文件路径** — 所有新增链接的路径必须 100% 准确，大小写敏感
3. **表格格式** — Markdown 表格的 | 符号和对齐必须严格
4. **RFC 版本号** — Architecture v2.3 (不是 v2.1), RoleRuntime 为 APPROVED (Blueprint)
5. **幽灵缺失** — Board 成员的 4 个 PROFILE 文件确实已存在吗? 验证一次

### 🛑 优雅降级

如在执行中遇到阻塞 (如某个文件不存在)：

1. **立即停止当前 Phase**
2. **记录具体错误** 至临时文件 `Temp_Reload_Blockers.md`
3. **向 @Prime 或协调者报告** 阻塞项
4. **等待指示后恢复**

不要跳过验证，直接强行推进，否则会导致系统一致性侵蚀。

---

## 预期产出清单

完成后，应产生以下文件/记录：

- ✅ `SOUL.md` (修改版，23+ 项)
- ✅ `Archive/Superseded/SOUL_20260212_pre_reload.md` (备份)
- ✅ `Report/20260212_SOUL_DeepReload_Analysis.md` (本报告)
- ✅ `Memories/Feedback/SOUL_DeepReload_DELIVERY.md` (执行成果单)
- ✅ `Hive/Bulletin.md` (追加 1 条 SESSION_UPDATE 消息)
- ✅ `GLOBAL_TODO.md` (新增 1 条完成记录)

---

## 后续维护计划

本次 Deep Reload 完成后，建议建立定期维护机制：

| 维护频率           | 触发条件     | 责任人        | 预计耗时  |
| :----------------- | :----------- | :------------ | :-------- |
| 每个 RFC 批准后    | RFC 状态变更 | 协调者        | 5-10 min  |
| 每次新 Worker 加入 | Worker 注册  | 协调者        | 10-15 min |
| 每个 Quarter       | 定期审查     | @Prime 或 @GM | 1-2 hours |

建立"SOUL.md Maintenance SOP"纳入 Standards/。

---

## 执行时间表

_仅供参考，实际时间由执行者决定_

| Phase                  | 预计耗时        | 建议时段             |
| :--------------------- | :-------------- | :------------------- |
| Phase 1 (备份检查)     | 5 min           | 任何时段             |
| Phase 2 (P1 修改)      | 60-90 min       | 专注时段，不中断     |
| Phase 3 (一致性验证)   | 30-60 min       | 验证时段，可检查阻塞 |
| Phase 4-5 (P2/P3 修改) | 90-120 min      | 可视情境进行         |
| Phase 6 (收尾)         | 15-30 min       | 任何时段             |
| **总计**               | **200-305 min** | **(3.3-5 小时)**     |

---

_"优雅的 reload，是对系统完整性的一次深呼吸。"_  
_"A graceful reload is a deep breath for system integrity."_
