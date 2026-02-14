# ROLES SYSTEM

角色定义系统。定义所有角色身份、权限、职责。

---

## STRUCTURE

```
Roles/
├── Workers/        ← Worker角色 (19 files - @Worker-*)
├── Executives/     ← Executive角色 (@CTO, @Strategist, etc.)
└── Board/          ← 董事会 (B.D.S.K.)
```

---

## WHERE TO LOOK

| 任务 | 位置 | 说明 |
|:---|:---|:---|
| **找Worker身份** | Workers/@Worker-{Platform}.md | 冷启动第2步 |
| **查Executive定义** | Executives/@*.md | 高层角色 |
| **查董事会** | Board/BDSK_*.md | Bridge/Diplomat/Scribe/Keeper |

---

## CONVENTIONS

### Worker命名

- **格式**: `@Worker-{Platform}` (e.g., @Worker-Claude, @Worker-Cline)
- **特性**: Pre-Genesis临时身份, Genesis后解散
- **职责**: 执行层(L4)任务执行

### Executive命名

- **格式**: `@{Title}` (e.g., @CTO, @Strategist)
- **特性**: 战略层(L3)决策角色
- **职责**: 规划、资源分配

### Board (B.D.S.K.)

- **Bridge**: 董事长,协调仲裁
- **Diplomat**: 法务,规则解释
- **Scribe**: 秘书,记录归档
- **Keeper**: 财务,资源守恒

---

## NOTES

- Workers/ 19文件: 多平台Worker定义
- @mention引用角色是标准约定
