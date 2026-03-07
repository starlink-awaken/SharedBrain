---
Type: User Manual
Status: ACTIVE
Version: 1.0.0
Target Audience: Masters, Architects, Avatars
Authority: docs/AGENTS.md
---

# B-OS 群体智能网络 (Holo-Swarm) 操作手册

欢迎来到 B-OS 的核心指挥舱。作为 Master (指挥官)，您不再是一个人在写代码，您是在调度一个跨越物理进程、拥有自我意识与代谢系统的数字族群。

## 一、 系统点火 (Ignition)

在任何操作开始前，必须先唤醒 B-OS 守护主脑，让底层的注册表和信箱开始运转。
```bash
./bos daemon start
```
*此时，后台会自动拉起预设的被动 Worker (如 `builtin_architect`)。*

## 二、 附身与接管 (Possession)

### 方式 1：通过 B-OS 原生 Shell (极客模式)
直接在根目录敲击 `./bos` 进入沉浸式环境。
```text
(bos) > radar      # 扫描全网在线兵力
(bos) > vision "帮我写一个前端页面"  # 直接将任务丢给 Orchestrator
(bos) > inbox      # 喝杯茶后，查阅底下 Worker 的奏折回执
```

### 方式 2：通过 OpenCode 附身 (推荐)
如果您正在使用 `oh-my-claudecode`，无需退出对话，直接输入：
```text
/skill bos-possess role="Sisyphus"
```
当前聊天机器人会瞬间“附身”为 B-OS 指挥官。它会主动帮您查看 `radar`，并请示您下一步的 `vision`（意图）。

### 方式 3：通过外部工具 (Cursor / Claude Desktop)
您可以将您昂贵的商业 IDE 变为您的私人副官。
1. 打开 Cursor 的 MCP 设置。
2. 添加 `bos-mcp` 服务，执行命令填写：`bos-mcp-server`。
3. 在对话框里对它说：“你是我的副官，调用 `agent_receive` 看看信箱里有什么活。”

## 三、 理解您的数字员工 (The Workers)

当您通过 `bos swarm vision` 发出一个宏大任务时，您不需要指定谁来做。

1. **自动撮合**：Orchestrator 会去 `CapabilityRegistry` 里找在线的“打工人”。
2. **按需唤醒 (On-Demand)**：如果没有闲置员工，系统会**当场**在后台临时拉起一个 `claude-code` 进程，并把它的寿命设置为 30 EU (约30秒)。
3. **冷酷代谢 (Metabolism)**：如果它卡死了，您不用管，D-Economy 会在 30 秒后拔掉它的物理电源 (`SIGKILL`)。
4. **自然选择 (Genesis)**：如果您交代的任务极难，而某个临时工完成得异常出色，您可能会在 `nucleus/Z-Spore/archetypes/roles/` 下突然发现多出了一个文件。那是系统觉得它太优秀了，自动为它“上了编制”（结晶化）。

## 四、 常见问题排查

**Q: 为什么我用 `/bos` 查 `radar` 什么都没有？**
A: 请确保您已经执行了 `./bos daemon start` 唤醒了守护主脑。

**Q: 为什么 `inbox` 里收到了 `StarvationError`？**
A: Worker 消耗的算力超过了分配给它的 EU 预算。它可能陷入了代码死循环，或者在等待用户输入（例如终端的 `[y/N]`），被系统的免疫监控器无情处决了。

**Q: 外部的 Worker 可以偷看别人的记忆吗？**
A: 绝对不可能。它们只收到了一个 HMAC-SHA256 签名的临时 Token 和 `bos://memory/xxx` URI。没有绝对路径，一旦越权，系统直接抛错。
