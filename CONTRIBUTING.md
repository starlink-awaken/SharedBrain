# 🤝 贡献指南

> ⚠️ **Pre-v2 说明**: 本文件来自 Architecture v2 之前的旧系统，引用的 B.D.S.K. 四角色模型和 Shell 工具链是旧版内容。
> Architecture v2 Genesis (APPROVED) 引入了 L0-L4 五层架构。本文件将在创世完成后按新架构重写。
> 当前阶段请参考 [`SOUL.md`](./SOUL.md) 作为入口。

感谢您对 SharedBrain 的兴趣！本指南将帮助您了解如何参与贡献。

---

## 目录

- [行为准则](#RULE-CONTRIB-COC)
- [如何贡献](#RULE-CONTRIB-HOWTO)
- [开发环境设置](#RULE-CONTRIB-ENV)
- [代码规范](#RULE-CONTRIB-STYLE)
- [提交规范](#RULE-CONTRIB-COMMIT)
- [测试要求](#RULE-CONTRIB-TEST)
- [文档要求](#RULE-CONTRIB-DOC)

---

<a id="RULE-CONTRIB-COC"></a>
## 行为准则

本项目遵循 **B.D.S.K. 四角色** 的协作精神：

- **Builder**: 积极建设，提出改进方案
- **Devil**: 建设性批评，帮助发现潜在问题
- **Sage**: 提供战略视角，确保方向正确
- **Keeper**: 守护项目一致性，维护代码质量

请以同样的精神参与讨论和贡献。

---

<a id="RULE-CONTRIB-HOWTO"></a>
## 如何贡献

### 1. 报告问题

通过以下方式报告问题：

1. 检查 [Inbox](Hive/Inbox/README.md) 或 [Bulletin](Hive/Bulletin.md) 是否已存在相关讨论
2. 创建新 Issue (在 Inbox 中投递消息)，包含：
   - 问题描述
   - 重现步骤
   - 期望行为
   - 实际行为
   - 环境信息 (OS, Shell 等)

### 2. 提交 Pull Request

1. Fork 本仓库
2. 创建功能分支：`git checkout -b feature/xxx`
3. 遵循代码规范进行开发
4. 添加测试和文档
5. 提交 PR，描述改动内容

### 3. 提出建议

对项目方向、功能设计有想法？在 [Bulletin](Hive/Bulletin.md) 发布消息进行讨论。

---

<a id="RULE-CONTRIB-ENV"></a>
## 开发环境设置

### 必需工具

| 工具       | 版本 | 用途     |
| :--------- | :--- | :------- |
| Bash       | 4.0+ | 脚本开发 |
| Shellcheck | 0.9+ | 代码检查 |
| Git        | 2.0+ | 版本控制 |

### 安装依赖

```bash
# macOS
brew install shellcheck

# Ubuntu/Debian
sudo apt-get install shellcheck
```

### 本地测试

```bash
# 运行所有测试
cd ~/SharedBrain

# 测试 board_meeting.sh
./Tools/board_meeting.sh help
./Tools/board_meeting.sh status
./Tools/board_meeting.sh start B "测试功能"

# 检查代码质量
shellcheck Tools/*.sh
```

---

<a id="RULE-CONTRIB-STYLE"></a>
## 代码规范

### Bash 脚本规范

所有 `.sh` 文件必须通过 Shellcheck：

```bash
# 检查所有脚本
shellcheck Tools/*.sh

# 必须通过，无警告
```

### 命名规范

| 类型 | 规范             | 示例                |
| :--- | :--------------- | :------------------ |
| 脚本 | `snake_case.sh`  | `board_meeting.sh`  |
| 变量 | `LOCAL_VARIABLE` | `SHARED_BRAIN_PATH` |
| 函数 | `snake_case()`   | `run_protocol_r()`  |
| 常量 | `UPPER_CASE`     | `TIMESTAMP`         |

### 代码结构

```bash
#!/bin/bash

# 1. 版权和描述
# =============================================================================
# Description
# =============================================================================

# 2. 配置
SHARED_BRAIN_PATH="${SHARED_BRAIN_PATH:-$HOME/SharedBrain}"

# 3. 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m'

# 4. 日志函数
log_info() {
    echo -e "${BLUE}[ℹ️]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[✓]${NC} $1"
}

# 5. 主要函数
main() {
    # ...
}

# 6. 入口
main "$@"
```

### 必须包含的函数

| 函数      | 用途                                                     |
| :-------- | :------------------------------------------------------- |
| `usage()` | 显示帮助信息                                             |
| `log_*()` | 日志输出 (log_info, log_success, log_warning, log_error) |

---

<a id="RULE-CONTRIB-COMMIT"></a>
## 提交规范

### 提交信息格式

```
<类型>(<范围>): <描述>

[可选的正文]

[可选的脚注]
```

### 类型

| 类型       | 描述      |
| :--------- | :-------- |
| `feat`     | 新功能    |
| `fix`      | Bug 修复  |
| `docs`     | 文档更新  |
| `style`    | 代码格式  |
| `refactor` | 重构      |
| `test`     | 测试相关  |
| `chore`    | 构建/工具 |

### 示例

```
feat(tools): 添加 Protocol H 状态对齐功能

- 自动统计当前状态
- 显示活跃 Sprint 信息
- 提供下一步建议

Closes #123
```

---

<a id="RULE-CONTRIB-TEST"></a>
## 测试要求

### 必须通过的测试

1. **Shellcheck**：`shellcheck Tools/*.sh` 无警告
2. **功能测试**：每个新功能必须有对应的功能测试
3. **帮助测试**：`./Tools/xxx.sh help` 正常显示

### 测试示例

```bash
# 1. Shellcheck 测试
shellcheck Tools/board_meeting.sh
# 预期: 退出码 0

# 2. 功能测试 - 帮助
./Tools/board_meeting.sh help | grep "Protocol"
# 预期: 输出包含 "Protocol"

# 3. 功能测试 - 状态
./Tools/board_meeting.sh status > /dev/null 2>&1
# 预期: 退出码 0
```

---

<a id="RULE-CONTRIB-DOC"></a>
## 文档要求

### 必须更新的文档

| 改动类型      | 必须更新的文档                      |
| :------------ | :---------------------------------- |
| 新增功能      | `README.md`                         |
| 新增 Protocol | `Protocols/README.md`               |
| 新增脚本      | `README.md` + 脚本内 `--help`       |
| 流程变更      | `Iteration/Sprint-N/Sprint-Plan.md` |

### 文档风格

- 使用中文标题
- 英文术语保持原文
- 代码块使用语法高亮
- 表格使用 Markdown 表格

---

## 评审流程

1. **自动检查**：CI 运行 Shellcheck 和功能测试
2. **代码评审**：Maintainer 进行代码审查
3. **反馈循环**：根据评审意见修改
4. **合并**：通过后合并到主分支

### 评审标准

| 标准       | 要求             |
| :--------- | :--------------- |
| Shellcheck | 0 警告           |
| 测试覆盖   | 新功能必须有测试 |
| 文档完整   | 必要的文档更新   |
| 代码质量   | 遵循本指南规范   |

---

## 常见问题

### Q: 如何添加新的 Protocol？

1. 在 `Protocols/` 目录创建 `X-ProtocolName.md`
2. 在 `Protocols/README.md` 添加协议说明
3. 在 `board_meeting.sh` 添加 `run_protocol_x()` 函数
4. 添加对应的模板生成逻辑
5. 更新 `README.md`

### Q: 如何修改现有 Protocol？

1. 修改 `Protocols/X-ProtocolName.md`
2. 更新 `board_meeting.sh` 中的对应函数
3. 运行功能测试确保兼容
4. 更新相关文档

### Q: 遇到 Shellcheck 警告怎么办？

**必须修复** 所有警告。可以使用 `# shellcheck disable=SCXXXX` 禁用特定规则，但需说明原因。

---

## 资源

- [Shellcheck 文档](https://www.shellcheck.net/)
- [Bash 最佳实践](https://mywiki.wooledge.org/BashGuide)
- [Git Flow](https://nvie.com/posts/a-successful-git-branching-model/)

---

感谢您的贡献！ 🎉

---

*最后更新: 2026-02-11*
*维护者: SharedBrain 虚拟项目委员会*
