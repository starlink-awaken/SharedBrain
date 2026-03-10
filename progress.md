# Progress Log

## 2026-03-10

### D-Immunity P3 — 运行时行为防御 (2026-03-10)
- 实现 RuntimeCallTracker：滑动窗口调用频率监控，BaseMembrane hook 注入点
- 实现 BehavioralFingerprintEngine：Welford 在线均值/标准差 + Z-score 异常检测 + 代谢冻结
- 增强 MetabolicLock：psutil 真实资源监控 + resource.setrlimit + eBPF 状态探测
- 新增 57 tests；全量 tests/unit/ 6790 passed (+196 vs baseline)
- HEAD: 675724cfa

- 已读取 `using-superpowers`、`planning-with-files`、`find-skills`、`brainstorming` 技能说明
- 已检查 `~/.codex` 根目录、`config.toml`、`mcp_registry.json`、`skills`、`superpowers`
- 已确认 `skills` CLI 可正常列出可安装技能
- 已生成并验证新的 `config.toml`、`profiles.json`、`startup.json` 草案
- 已备份原始用户配置到工作区 `tmp/*.before`
- 已将新配置写入 `~/.codex`，并将启动默认 profile 改为 `agent-core`
- 已安装双栈 agent 开发相关 skills 到 `~/.codex/skills`
- 已修复 `~/.codex/tool-profiles/codex_profile_manager.py` 的符号链接删除 bug
- 已成功执行 `python3 ~/.codex/tool-profiles/codex_profile_manager.py apply agent-core`
- 已验证当前活跃技能、MCP 与 profile 状态
- 已将旧 `codex` 配置中的第三方 token 迁移到 `~/.zsh/conf.d/99-api-keys.local.zsh`
- 已备份原私有密钥文件为 `99-api-keys.local.zsh.bak.<timestamp>`
- 已用新 `zsh` 进程验证 `BIGMODEL_API_KEY`、`Z_AI_API_KEY` 和 `codex` alias
- 已实测 `agent-research`、`agent-ops` profile 可正常切换
- 已将当前工作基线切回 `agent-core`
- 已修复 `~/.codex/tool-profiles/codex-start` 的失效二进制路径问题
- 已验证底层 Codex 二进制版本为 `codex-cli 0.113.0`
- 已实测 `agent-ui` profile 可正常切换
- 已新增 `~/.codex/prompts/agent-kickoff.md`
- 已新增 `~/.codex/prompts/agent-debug.md`
- 已将 `codex-start` 改为仅在交互启动时自动套 profile
- 已新增 `~/.codex/prompts/agent-bootstrap.md`
- 已新增 `~/.codex/prompts/agent-observability.md`
- 已新增 `~/.codex/prompts/agent-sop.md`
