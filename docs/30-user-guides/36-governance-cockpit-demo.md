---
Type: Guide
Status: ACTIVE
Layer: L4
Summary: Governance cockpit demo guide — generate snapshot pages, HTML mocks, and demo bundles for Hive Sovereignty reviews
Updated: '2026-03-26'
Authority: docs/40-operations/hive-sovereignty-runbook.md
---

# Governance Cockpit Demo Guide

这份指南面向想快速演示 Hive Sovereignty 治理驾驶舱的同学。目标很简单：不用翻源码，直接生成可看的页面样板。

## 1. 单 task 终端快照

先看最轻的一层：

```bash
bos governance cockpit --task-id <task-id> --snapshot
```

适合：

- 终端快速演示
- 值班时先看主动作和风险
- 在不落盘的情况下验证当前 task 的治理状态

## 2. 单 task HTML mock

如果要给前端、产品或别的协作者看页面样板，用：

```bash
bos governance cockpit --task-id <task-id> --snapshot --html
```

这会输出一份完整 HTML 文档，包含：

- hero 区
- signals 区
- actions 区

## 3. 单 task HTML 落盘

如果要直接生成文件：

```bash
bos governance cockpit --task-id <task-id> --snapshot --html --output /tmp/cockpit.html
```

适合：

- 本地浏览器预览
- 发给前端做对照
- 做截图或录屏演示

## 4. 单 task demo bundle

如果希望顺手带一个目录页：

```bash
bos governance cockpit --task-id <task-id> --snapshot --html --bundle-dir /tmp/cockpit-demo
```

会生成：

- `index.html`
- `<task-id>.html`
- `manifest.json`

## 5. 多 task demo bundle

如果要做一个更像总览页的演示目录：

```bash
bos governance cockpit \
  --task-id <task-id> \
  --snapshot --html \
  --bundle-dir /tmp/cockpit-demo \
  --bundle-tasks task-a,task-b
```

会生成：

- `index.html`
- `<task-id>.html`
- `task-a.html`
- `task-b.html`
- `manifest.json`

并且 `index.html` 现在已经会：

- 按风险分组
- 优先展示更高风险 task
- 给出 `Total Tasks / Critical / Attention / Stable`
- 给出 `Last Updated / Generated At`

同时会生成 `manifest.json`，适合给：

- 前端 mock 直接读取
- demo tooling 自动发现 task 页面
- 脚本化消费 bundle，而不是去反解析 `index.html`

`manifest.json` 现在还会附带 `summary`，包含：

- `total_tasks`
- `critical`
- `attention`
- `contained`
- `stable`

这样上层 consumer 连首页摘要都不用再自己从 task 列表里数。

此外还会附带：

- `index_page`
- `primary_page`
- `generated_at`
- `pages.index`
- `pages.primary`
- `pages.tasks`

这样上层如果要直接打开默认入口页、定位主 task 页面，或者判断产物新鲜度，也不用自己猜。

## 6. 建议的演示顺序

最顺手的一套演示顺序是：

1. 先跑 `--snapshot`，确认终端快照口径对
2. 再跑 `--snapshot --html --output ...`，确认单页视觉对
3. 最后跑 `--bundle-dir` 或 `--bundle-dir --bundle-tasks ...`，做目录式演示

## 7. 什么时候用哪种模式

- 只想看主动作：`--snapshot`
- 想给页面样板：`--snapshot --html`
- 想产出单页文件：`--snapshot --html --output ...`
- 想做演示目录：`--snapshot --html --bundle-dir ...`
- 想做多 task 总览：`--snapshot --html --bundle-dir ... --bundle-tasks ...`

## 8. 仓库内置 showcase 页面

如果只是想快速看一眼静态样板，而不是现场生成页面，可以直接打开：

- [`37-governance-cockpit-demo-showcase.html`](37-governance-cockpit-demo-showcase.html)

这页适合：

- 给前端快速对齐布局层次
- 给产品或值班同学看治理 cockpit 长什么样
- 在不运行命令的情况下直接预览 demo 风格
