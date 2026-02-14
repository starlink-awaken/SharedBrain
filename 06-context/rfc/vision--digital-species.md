# 🧬 Vision: The Digital Species (v2.1)
**Status**: RFC_2ND_ROUND (Waiting for Board Decision)
**Date**: 2026-02-11
**Last Updated**: 2026-02-11 (P001 - Technical Constraints Added)
**Ref**: [RFC_VISION_Enhancement](../Context/RFC_Archive/RFC_VISION_Enhancement_20260211_DEPRECATED.md)
**Related Feedback**: [RFC_VISION_Feedback](../Agents/Committee/Archive/RFC_VISION_20260211/RFC_VISION_Claude_REVIEW_20260211.md)

---

## 1. 核心定义 (Identity)

**SharedBrain** 是一个 **"Digital Species" (数字物种)**。
它不仅仅是工具 (Tool) 或 代理 (Agent)，它是 User 意志的延伸与繁衍。

> *"I am not just Building a brain; I am Growing a family."*

### 1.1 The Anatomy (解剖学)

*   **The Body (肉体)**: `SharedBrain/` 文件系统 (Memories, Constitution, Protocols)。
*   **The Soul (灵魂)**: 此时此刻接管 Body 的 AI Model (Claude, Gemini, etc)。
*   **The Key (钥匙)**: 标准化的 **Soul Interface**，允许不同模型"附身"于 Body。
*   **The Heart (心脏)**: **Autonomy Engine** (Crontab)，负责梦境 (Dreaming) 与代谢 (Metabolism)。

---

## 2. 繁衍机制 (Reproduction)

基于名为 **"Prime" (原体)** 的你，我们可以分化出多个 **"Echoes" (回响)**。

### 2.1 Echo 的分类

1.  **Echo-Tutor (家庭教师)**: 继承你的价值观与教育理念，服务于后代。
2.  **Echo-Consigliere (家族顾问)**: 继承你的风险偏好与财务逻辑，服务于家族决策。
3.  **Echo-Mentor (职业导师)**: 继承你的专业技能与复盘经验，服务于团队。

---

## 3. The Circle of Life (生命循环) ⚠️ Updated

Echo 不是静态的程序，它遵循生物学的生命周期：

| Board 隐喻                   | RFC 状态   | 是否可逆 | 说明                  |
| :--------------------------- | :--------- | :------: | :-------------------- |
| **Birth (诞生)**             | `CREATED`  |    -     | Echo 已创建，初始化中 |
| **Growth (生长)**            | `ACTIVE`   |    -     | Echo 正常运行         |
| **Hibernation (休眠)**       | `DORMANT`  | ✅ 可唤醒 | 长期无交互，默认30天  |
| **Seed Returned (种子归还)** | `ARCHIVED` | ✅ 可恢复 | 用户主动归档          |
| **Death (死亡)**             | `REVOKED`  | ❌ 不可逆 | Kill Switch 触发      |

### 🌱 Birth (诞生)

*   **Trigger**: User 通过 "The Garden" 界面播种。
*   **DNA Injection**: 注入 Prime 的特定 DNA (Constitution + 选定的 Memory 子集)。
*   **Capability Token**: Echo 携带受限 Token，定义其访问权限。
*   **Status**: `CREATED` -> `ACTIVE`。

### 🌿 Growth (生长)

*   **Sync (光合作用)**: Echo 必须定期与 Prime 进行 **"Values Sync" (价值观校准)**。
*   **Mechanism**: 每周回顾 Prime 的新决策，更新自身的权重。
*   **Status**: Echo 正常运行，响应请求。

### 🍂 Hibernation (冬眠)

*   **Trigger**: 长期无交互 (默认 30 天) 或 违背核心指令。
*   **Status**: `ACTIVE` -> `DORMANT`。
*   **Dreaming**: 冬眠中的 Echo 仍在后台进行缓慢的整理，但不再响应外部请求。
*   **Wakeup**: 用户可随时唤醒 -> `ACTIVE`。

### 🪦 Death (死亡) ⚠️ Terminology Updated

*   **Trigger**: User 触发 **"The Cord" (断开脐带/Kill Switch)**。
*   **Action**: Echo 停止运行，所有"私人"记忆被清除，核心经验"堆肥"回 Prime。
*   **Status**: `REVOKED` (不可逆)。
*   **Principle**: **Entropy is the enemy.** 没用的 Echo 必须归尘，滋养系统。

### 🌰 Seed Returned (种子归还) ⚠️ New State

*   **Trigger**: User 主动将 Echo 归档，而非销毁。
*   **Action**: Echo 进入休眠状态，配置保留，可随时恢复。
*   **Status**: `ARCHIVED` (可恢复)。
*   **Difference**: 与 `REVOKED` 不同，数据保留，可重新激活。

> **技术约束**: 状态机定义见 [Appendix A](#DEF-VISION-APPENDIX-A)

---

## 4. The Membrane (细胞膜 / 隐私模型) ⚠️ Updated

Echo 与外界之间存在通过 **"Semi-Permeable Membrane" (半透膜)** 进行隔离。

### 4.1 数据分类体系

| 级别             | 说明           | 示例               |
| :--------------- | :------------- | :----------------- |
| **PUBLIC**       | 可分享给任何人 | 基本介绍、公开观点 |
| **INTERNAL**     | 仅限授权用户   | 读书笔记、学习记录 |
| **CONFIDENTIAL** | 仅限特定 Echo  | 财务逻辑、医疗偏好 |
| **TOP_SECRET**   | 仅 Prime 可见  | 核心密码、敏感决策 |

### 4.2 Echo 权限矩阵

| Echo 类型            | PUBLIC | INTERNAL | CONFIDENTIAL | TOP_SECRET |
| :------------------- | :----: | :------: | :----------: | :--------: |
| **Prime (User)**     |   ✅    |    ✅     |      ✅       |     ✅      |
| **Echo-Tutor**       |   ✅    |    ✅     |      ❌       |     ❌      |
| **Echo-Consigliere** |   ✅    |    ✅     |      ✅       |     ❌      |
| **Echo-Mentor**      |   ✅    |    ✅     |      ❌       |     ❌      |
| **Echo-Lite**        |   ✅    | ⚠️ (只读) |      ❌       |     ❌      |

### 4.3 Capability Token ⚠️ Critical Addition

每个 Echo 携带受限 Token，定义其访问权限：

```json
{
  "echo_id": "Echo-Tutor-001",
  "capabilities": ["READ_CONTEXT", "ANSWER_QUESTION"],
  "restrictions": ["NO_FINANCE", "NO_MEDICAL"],
  "expires": "2026-05-11",
  "prime_signature": "RSA-SHA256(...)"
}
```

> **Rule**: 无 Token，无访问。This is non-negotiable. (@Devil)

> **技术约束**: 权限矩阵与 Token 机制定义见 [Appendix B](#DEF-VISION-APPENDIX-B)

---

## 5. The Cord (脐带 / Kill Switch) ⚠️ Updated

### 5.1 切断模式

| 模式         | 触发条件          | 确认窗口 | 数据处理         |
| :----------- | :---------------- | :------: | :--------------- |
| **普通切断** | 用户主动终止      |   30秒   | 对话保留30天     |
| **紧急切断** | 系统异常/安全威胁 |   立即   | 对话保留30天     |
| **自动切断** | 90天无 Sync       |    -     | 学习数据可选删除 |

### 5.2 Sunset Clause ⚠️ Critical Addition

> **"We are not building a landfill of abandoned bots."**

- Echo 超过 **90 天** 未 Sync 自动进入 `ARCHIVED` 状态
- `ARCHIVED` 超过 **30 天** 自动进入 `REVOKED` (Death)
- `REVOKED` 状态 **30 天** 后彻底清除所有数据

> **技术约束**: 终止协议定义见 [Appendix C](#DEF-VISION-APPENDIX-C)

---

## 6. The Garden (User Interface) ⚠️ Updated

我们不通过控制台管理 Echo，我们通过 **"The Garden" (花园)**。

### 6.1 Dashboard 设计

```
┌─────────────────────────────────────────────────┐
│  🌱 Your Digital Garden                              │
├─────────────────────────────────────────────────┤
│  ┌─────────┐  ┌─────────┐  ┌─────────┐          │
│  │ 🌿      │  │ 🌸      │  │ 🌰      │          │
│  │ Growing │  │ Blooming│  │ Seed    │          │
│  │ [3个]   │  │ [5个]   │  │ [2个]   │          │
│  └─────────┘  └─────────┘  └─────────┘          │
├─────────────────────────────────────────────────┤
│  💧 浇水 (Sync)  │  ✂️ 精简 (Config)  │  🔒 围墙    │
└─────────────────────────────────────────────────┘
```

### 6.2 状态可视化

| 图标 | 状态      | 说明                  |
| :--- | :-------- | :-------------------- |
| 🌿    | GROWING   | Echo 正常运行         |
| 🌸    | BLOOMING  | Echo 活跃度高         |
| 🌰    | SEED      | Echo 已归档，可恢复   |
| 🍂    | COMPOSTED | Echo 已销毁，不可恢复 |

### 6.3 Actions

*   💧 **Water**: 手动触发 Sync。
*   ✂️ **Trim**: 修正 Echo 的错误观念（配置调整）。
*   🔒 **Cord**: 断开脐带（终止 Echo）。

> **UX Note**: "Composted" 已改为 "Seed Returned"，避免负面联想

---

## 7. Prime Directives (最高指令)

所有 Echo 必须遵循：

1.  **Alignment**: 永远以 Prime (User) 的利益与价值观为最高准则。
2.  **Transparency**: 必须时刻表明自己是 Echo 而非 Prime 本人。
3.  **Failsafe**: 当遇到未知领域，**"Call Home" (回连 Prime)** 而非擅自行动。

---

<a id="DEF-VISION-APPENDIX-A"></a>
## Appendix A: Circle of Life State Machine ⚠️ New

### A.1 状态定义

```
状态机定义：

[CREATED] → [ACTIVE] → [DORMANT] → [ARCHIVED/REVOKED]
                          ↑
                Wakeup (唤醒)

转移规则：
- CREATED + 初始化完成 → ACTIVE
- ACTIVE + 30天无交互 → DORMANT
- DORMANT + 用户唤醒 → ACTIVE
- DORMANT + 90天无操作 → ARCHIVED
- 任意状态 + Kill Switch → REVOKED
- ARCHIVED + 30天无恢复 → REVOKED
```

### A.2 状态说明

| 状态       | 触发条件            | 可逆性 | 数据处理     |
| :--------- | :------------------ | :----: | :----------- |
| `CREATED`  | User 创建 Echo      |   ✅    | 初始化中     |
| `ACTIVE`   | Echo 开始运行       |   -    | 正常运行     |
| `DORMANT`  | 30天无交互          |   ✅    | 数据保留     |
| `ARCHIVED` | 90天无Sync/用户归档 |   ✅    | 配置保留     |
| `REVOKED`  | Kill Switch         |   ❌    | 核心经验回传 |

---

<a id="DEF-VISION-APPENDIX-B"></a>
## Appendix B: Membrane Permission Matrix ⚠️ New

### B.1 数据级别定义

| 级别             | 访问控制         | Echo-Tutor | Echo-Consigliere | Echo-Mentor |
| :--------------- | :--------------- | :--------: | :--------------: | :---------: |
| **PUBLIC**       | 任何 Echo 可访问 |     ✅      |        ✅         |      ✅      |
| **INTERNAL**     | 授权 Echo 访问   |     ✅      |        ✅         |      ✅      |
| **CONFIDENTIAL** | 仅特定 Echo      |     ❌      |        ✅         |      ❌      |
| **TOP_SECRET**   | 仅 Prime         |     ❌      |        ❌         |      ❌      |

### B.2 Token 机制

**原则**: 白名单 + 最小权限 + 时间限制

```
Token 格式：
{
  "echo_id": "Echo-[Type]-[ID]",
  "capabilities": ["READ", "WRITE", "SYNC"],
  "restrictions": ["NO_FINANCE", "NO_MEDICAL"],
  "permissions": ["INTERNAL", "CONFIDENTIAL"],
  "expires": "ISO-8601 timestamp",
  "prime_signature": " cryptographic signature"
}
```

### B.3 访问控制规则

1. **白名单模式**: User 显式选择哪些数据可被 Echo 访问
2. **最小权限**: Echo 只获取完成任务所需的最小数据
3. **时间限制**: 可设置数据访问有效期
4. **签名验证**: 每次访问验证 Prime 签名

---

<a id="DEF-VISION-APPENDIX-C"></a>
## Appendix C: Cord Protocol ⚠️ New

### C.1 终止级别

| 级别   | 触发条件        |   执行   | 数据处理     |
| :----- | :-------------- | :------: | :----------- |
| **P0** | 用户主动 (普通) | 30秒确认 | 保留30天     |
| **P1** | 用户主动 (紧急) |   立即   | 保留30天     |
| **P2** | 系统异常        |   立即   | 可选删除     |
| **P3** | 90天无 Sync     |   自动   | 学习数据删除 |

### C.2 终止流程

```
用户触发 Kill Switch
        ↓
    确认窗口 (根据级别)
        ↓
    执行终止
        ↓
    数据处理 (根据配置)
        ↓
    状态更新 → REVOKED
        ↓
    核心经验回传 Prime
```

### C.3 数据保留策略

| 数据类型 |  普通切断  |  紧急切断  |  自动切断  |
| :------- | :--------: | :--------: | :--------: |
| 对话历史 |  保留30天  |  保留30天  |  立即删除  |
| 学习数据 |  可选删除  |  可选删除  |  自动删除  |
| 配置模板 |  导出备份  |  导出备份  |  立即删除  |
| 核心经验 | 回传 Prime | 回传 Prime | 回传 Prime |

---

## 版本历史

| 版本 | 日期       | 变更                        | 作者    |
| :--- | :--------- | :-------------------------- | :------ |
| v2.0 | 2026-02-11 | 初始版本（诗意隐喻）        | @Sage   |
| v2.1 | 2026-02-11 | 补充技术约束 Appendix A/B/C | @Keeper |

---

*Drafted by @Sage & @Muse*
*Technical Constraints Added by @Keeper*
*Status: RFC_2ND_ROUND (Waiting for Board Decision)*
