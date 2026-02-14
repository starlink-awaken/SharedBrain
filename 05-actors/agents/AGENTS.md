# AGENTS COLLABORATION WORKSPACE

Agent协作空间。董事会、委员会、实施工作区。

---

## STRUCTURE

```
Agents/
├── Board/              ← 董事会会议
├── Committee/          ← 委员会工作
│   └── Active/         ← 活跃委员会
│       └── RFC_ARCH_v2_20260211/  (15 files)
└── Implementation/     ← 实施工作区
    └── Active/         ← GLOBAL_TODO.md
```

---

## WHERE TO LOOK

| 任务 | 位置 | 说明 |
|:---|:---|:---|
| **查全局待办** | Implementation/Active/GLOBAL_TODO.md | 冷启动第4步 |
| **查RFC协作** | Committee/Active/RFC_*/ | RFC审批协作 |
| **查董事会决议** | Board/*.md | B.D.S.K.会议记录 |

---

## CONVENTIONS

- **Active/**: 活跃工作区,完成后归档
- **GLOBAL_TODO**: 全局任务跟踪,冷启动必查
- **RFC协作**: 每个大型RFC有专属协作目录

---

## NOTES

- Committee/Active/RFC_ARCH_v2_20260211/ 15文件: 架构RFC协作深度
- GLOBAL_TODO是任务同步点
