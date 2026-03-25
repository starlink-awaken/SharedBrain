# Cockpit Mode Contract

## 1. 目的

`Cockpit Mode Contract` 用于定义“附身模式如何作为驾驶舱控制群体模式”。

第一阶段不重做 orchestration runtime，只建立最小控制平面绑定，让：

- `PossessionSession`
- `WorkerContext`
- `Hatcher` 启动环境

能共享一致的驾驶舱控制元数据。

## 2. 最小字段

当前兼容轨要求以下字段可被稳定传递：

- `control_plane`
- `controller_session_id`
- `controller_node_id`

同时复用已有：

- `owner_id`
- `governance_scope`
- `risk_tier`

## 3. 当前约束

- 只有 `cockpit_mode=true` 的 possession session 才能投影为驾驶舱绑定
- 驾驶舱绑定只负责控制平面元数据传播，不直接执行审批或调度
- worker 的执行模式仍为 `collective`

## 4. 一阶段实现策略

- `cockpit_binding_from_session(session)` 从附身会话生成控制绑定
- `apply_cockpit_binding(ctx, binding)` 把控制绑定投影到 `WorkerContext`
- `Hatcher` 在 `soul_context.cockpit_mode=true` 时注入对应环境变量

## 5. 成功标准

满足以下条件即可认为第一阶段完成：

1. cockpit possession 可以生成控制平面绑定
2. worker context 可以保留控制平面字段
3. 外部 agent 进程可以从环境变量读到控制平面字段
