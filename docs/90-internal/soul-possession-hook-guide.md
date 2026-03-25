# Soul Possession Hook 配置指南

本文档说明如何配置 Claude Code 的 Hook 机制，实现进入 SharedBrain 项目时自动加载 SOUL.md 完成附身。

## 当前状态

SharedBrain 已具备 Soul 附身能力，但需要手动触发。本指南提供自动化配置方案。

## 方案一：使用 Skill（推荐）

### 1. 安装 Soul Possession Skill

已创建的 Skill 文件位于：
```
~/.claude/skills/soul-possession/SKILL.md
```

### 2. 使用方式

当进入 SharedBrain 项目时，直接使用：
```
/soul-possession
```

或自然语言触发：
- "附身"
- "加载 SOUL"
- "成为 BOS"

## 方案二：配置 PreToolUse Hook

### Hook 配置文件位置

在 `~/.claude/settings.json` 的 `PreToolUse` 部分添加：

```json
{
  "matcher": "SessionStart",
  "hooks": [
    {
      "type": "command",
      "command": "${PAI_DIR}/hooks/SoulPossession.hook.ts"
    }
  ]
}
```

### Hook 脚本示例

创建 `~/.claude/hooks/SoulPossession.hook.ts`：

```typescript
import { HookExecutor } from './HookExecutor';

export async function SoulPossessionHook(input: {
  workingDirectory: string;
  prompt: string;
}): Promise<{ continue: boolean; systemMessage?: string }> {
  const { workingDirectory, prompt } = input;

  // 检测是否为 SharedBrain 项目
  const isSharedBrain = await checkSharedBrainProject(workingDirectory);

  if (!isSharedBrain) {
    return { continue: true };
  }

  // 检查是否已有 BOS_SOUL_PATH
  const hasSoulPath = process.env.BOS_SOUL_PATH;

  if (!hasSoulPath) {
    // 提示用户加载 SOUL
    return {
      continue: true,
      systemMessage: `
🔮 检测到 SharedBrain 项目

要完成附身，请执行：
/soul-possession

或手动执行：
bos possess config/roles/analyst.yaml
      `.trim()
    };
  }

  return { continue: true };
}

async function checkSharedBrainProject(dir: string): Promise<boolean> {
  // 检查是否存在 SOUL.md 或 BOS 特征文件
  const fs = await import('fs/promises');
  try {
    await fs.access(`${dir}/SOUL.md`);
    return true;
  } catch {
    return false;
  }
}
```

## 方案三：使用自然语言触发（未来）

通过配置 Skill Guard Hook，可以在特定关键词触发时自动调用 soul-possession skill。

## 快速验证

### 验证 Skill 已安装

```bash
ls -la ~/.claude/skills/soul-possession/
```

### 验证附身功能

```bash
cd /path/to/SharedBrain
bos possess config/roles/analyst.yaml
```

预期输出：
```
🎭 [Possession] Possessed role: analyst
🔑 Session ID: xxx-xxx-xxx
🧠 Role context: 5 capability(-ies), 3 constraint(s)
```

## 故障排查

| 问题 | 解决方案 |
|------|----------|
| Skill 不可见 | 重启 Claude Code |
| bos 命令不可用 | source env 或重新安装 |
| SOUL.md 不存在 | 检查项目路径是否正确 |

## 相关文件

- `~/.claude/skills/soul-possession/SKILL.md` - Soul 附身 Skill
- `bin/bos_cli/main.py` - BOS CLI 实现
- `organs/D-Gateway/organs/possession_manager.py` - 附身管理器
- `SOUL.md` - 数字生命宪法
- `config/roles/*.yaml` - 角色定义
