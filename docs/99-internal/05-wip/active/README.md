---
Type: DomainNavigator
Layer: L1
Domain: docs/99-internal/05-wip/active
Status: ACTIVE
Updated: 2026-05-28
Authority: docs/AGENTS.md
Keywords: [active-docs, active-program, ecosystem-control-plane, capability-map, portfolio-registry, integration-model, verbs, operator-journey, release, glossary]
Summary: Router for the current active packet centered on the ecosystem control-plane program, capability map SSOT, workspace portfolio registry, integration model, verbs taxonomy, operator journey, and supporting active docs.
---

# 🚦 docs/99-internal/05-wip/active/ — Active Docs Router

## 🗺️ 位置与职责

> 本目录承载当前主线 active packet。
> 当前 router 以 ecosystem control plane program 为中心，收敛当前 active program、
> capability map SSOT、workspace portfolio registry、integration model、verbs taxonomy、operator journey、release gate、glossary 与 review packet；历史 HIVE-CONTINUUM 材料保留为支持上下文，不再作为当前主线 program。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | active packet 总入口 | 首次进入 active docs |
| `20260524-ecosystem-control-plane-program.md` | 当前 active program | 查看当前 phase goals、operator journey 与 vocabulary |
| `20260524-ecosystem-capability-map.yaml` | capability map SSOT | 查看 sibling capabilities 的结构化分类与接入形态 |
| `20260528-workspace-portfolio-registry.yaml` | workspace portfolio registry SSOT | 查看 family-level project cards、journey role 与 capability references |
| `20260529-flagship-research-journey.yaml` | flagship journey contract SSOT | 查看 activation chain、primary backplanes 与 result-home fields |
| `20260524-ecosystem-integration-model.yaml` | integration model SSOT | 查看 capability 的接入方式、信任边界、读写路径与降级姿态 |
| `20260524-ecosystem-discovery-surface.yaml` | discovery surface SSOT | 查看 discover capability 阶段的统一入口、首跳命令与主 surface |
| `20260524-ecosystem-control-plane-verbs.yaml` | control-plane verbs taxonomy | 查看 operator verbs 的统一语义、daemon 需求与治理姿态 |
| `20260524-ecosystem-operator-journey.yaml` | unified operator journey | 查看 control-plane mainline 阶段、交接关系与 closure evidence |
| `release-readiness-checklist.md` | 当前发布准备清单 | 进入 release / integration gate 前 |
| `glossary.md` | 当前冻结术语 | 对齐 truth object、approval、blast radius 词汇 |
| `quarterly-review-template.md` | 季度复盘模板 | 做阶段复盘或 evidence 收口 |

## 🕰️ Historical context

- `20260327-hive-next-phase-plan.md` — 前一轮 HIVE-CONTINUUM active plan；保留为历史支持材料，不再代表当前 active program。

## ✍️ 操作规范

- 新增 current-state active docs 时，优先挂到本 router，而不是把入口散落到架构页。
- 当前 active packet 变更时，优先同步 `20260524-ecosystem-control-plane-program.md`、`20260524-ecosystem-capability-map.yaml`、`20260528-workspace-portfolio-registry.yaml`、`20260529-flagship-research-journey.yaml`、`20260524-ecosystem-integration-model.yaml`、`20260524-ecosystem-discovery-surface.yaml`、`20260524-ecosystem-control-plane-verbs.yaml`、`20260524-ecosystem-operator-journey.yaml`、`release-readiness-checklist.md` 与 `glossary.md`。
- 历史计划可保留引用，但必须明确标注为 historical / supporting context。

## 🔗 依赖关系

- 上级导航：`docs/25-implementation/active/README.md`
- 当前 active program：`20260524-ecosystem-control-plane-program.md`
- capability map SSOT：`20260524-ecosystem-capability-map.yaml`
- workspace portfolio registry：`20260528-workspace-portfolio-registry.yaml`
- flagship journey contract：`20260529-flagship-research-journey.yaml`
- integration model SSOT：`20260524-ecosystem-integration-model.yaml`
- discovery surface SSOT：`20260524-ecosystem-discovery-surface.yaml`
- control-plane verbs taxonomy：`20260524-ecosystem-control-plane-verbs.yaml`
- unified operator journey：`20260524-ecosystem-operator-journey.yaml`
- 发布准备：`release-readiness-checklist.md`
- 冻结术语：`glossary.md`
- 季度复盘模板：`quarterly-review-template.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/05-wip/active/README.md
```

## 📚 文档位置

- 当前 active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- capability map SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-capability-map.yaml`
- workspace portfolio registry：`docs/99-internal/05-wip/active/20260528-workspace-portfolio-registry.yaml`
- flagship journey contract：`docs/99-internal/05-wip/active/20260529-flagship-research-journey.yaml`
- integration model SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-integration-model.yaml`
- discovery surface SSOT：`docs/99-internal/05-wip/active/20260524-ecosystem-discovery-surface.yaml`
- control-plane verbs taxonomy：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-verbs.yaml`
- unified operator journey：`docs/99-internal/05-wip/active/20260524-ecosystem-operator-journey.yaml`
- 发布准备：`docs/99-internal/05-wip/active/release-readiness-checklist.md`
- 冻结术语：`docs/99-internal/05-wip/active/glossary.md`
- 季度复盘模板：`docs/99-internal/05-wip/active/quarterly-review-template.md`
- 历史 supporting context：`docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`

## 🔄 如何更新本文件

- 当前 active packet 更换主线 program 时更新路由表与 historical context。
- 若 supporting docs 增减，保持当前 capability/integration/discovery/program/verbs/journey/release/glossary 核心入口与历史说明一致。
- 修改后运行 `context_compiler --validate`。
