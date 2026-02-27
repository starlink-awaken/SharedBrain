"""System status & identity command handlers.

Commands: status, whoami, health, hygiene, capability, v5_status, help
"""

_HELP_TEXT = """
\033[1m🧠 SharedBrain CLI — 命令速查表\033[0m
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

\033[1m【身份 & 状态】\033[0m
  status        系统总览 (层级、成熟度、合规性)
  v5_status     V5 主权沙箱状态 (EU余额、Resonance)
  whoami        当前身份 & Trust Circle
  capability    已实现能力清单 (加 --all 显示全部)

\033[1m【健康 & 安全】\033[0m
  health        治理健康报告 (命名/结构违规)
  immune        全库安全扫描 (凭据泄露/恶意代码)
  hygiene       认知噪声检查 (冗余/孤立片段)
  heal <id>     修复隔离事件 (需要 event_id)
  sudo <cmd>    特权提升执行 (300s 肾上腺素)

\033[1m【治理 & 审计】\033[0m
  check         治理合规检查 (frontmatter/命名/结构)
  audit         一致性审计 (跨层级引用)
  synapse       突触持久化 + 治理检查
  sync          治理同步 (更新追踪文件)

\033[1m【提案驱动开发 PDD — RFC-020】\033[0m
  pdd-status    RFC 仪表盘 (active/draft/all)
  propose <标题> 新建提案 (自动分配 RFC ID + 注册 DB)
  close <RFC-ID> 关闭提案 (校验任务完成 + 写复盘存根)

\033[1m【知识 & 检索】\033[0m
  find <q>      内部知识搜索
  recall <q>    向量记忆召回
  recap         最近事件回放
  symbol <q>    代码符号检索 (函数/类)
  context <p>   文件/目录速览 (token 高效)

\033[1m【记忆 & 学习】\033[0m
  learn <id> <content>   持久化学习片段
  think <text>           缓冲思考 (Pulsar 下次持久化)
  dream                  被动记忆整合 (离线模式)
  sync-mind <tid>        思维状态快照

  qmd index              QMD 存储统计
  qmd get <id> [seg]     获取节点 (可选指定段落)
  qmd search <tag>       按标签搜索

  memrl intent <d> <g>   捕获意图
  memrl exp <id> <a> <r> <f>  记录经验
  memrl gene <id>        从高质量经验蒸馏基因
  memrl utility <id>     查询意图效用分数

  offline sync           同步离线待处理操作
  offline cache get <k>  读取缓存
  offline cache set <k> <v>  写入缓存

\033[1m【执行 & 流程】\033[0m
  ask <q>       注入查询 (异步，结果在 09-output)
  code <plan>   受控代码执行 (ILS 沙箱)
  flow <sop>    执行 SOP 流程 (如: flow neuroflow)
  complete [id] 完成任务并结算效用分数

\033[1m【演化 & 可视化】\033[0m
  evolve        触发成熟度演化周期
  metabolize    AMP 代谢 (消化待处理思考)
  visualize     生成系统相干图 (matrix_graph.mmd)
  gcpp          生成/更新各层 INDEX.md

\033[1m【系统总线】\033[0m
  bus <type> <payload>   向事件总线注入消息
  dashboard              启动全景可视化面板 (TUI)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
提示: 多数命令支持中文别名，如 ask=提问, find=检索, status=状态
"""


def _status(args, ctx):
    return ctx['bridge'].status()


def _whoami(args, ctx):
    return ctx['bridge'].whoami()


def _health(args, ctx):
    return ctx['bridge'].health()


def _hygiene(args, ctx):
    return ctx['bridge'].hygiene()


def _capability(args, ctx):
    show_all = "--all" in ctx['argv'] or "-a" in ctx['argv']
    return ctx['bridge'].capability(show_all=show_all)


def _v5_status(args, ctx):
    return ctx['bridge'].v5_status()


def _help(args, ctx):
    return _HELP_TEXT


SYSTEM_COMMANDS = {
    # status
    "status": _status, "状态": _status, "check_status": _status,
    # whoami
    "whoami": _whoami, "身份": _whoami,
    # health
    "health": _health, "健康": _health,
    # hygiene
    "hygiene": _hygiene, "减负": _hygiene, "卫生": _hygiene,
    # capability
    "capability": _capability, "能力": _capability, "features": _capability,
    # v5_status
    "v5_status": _v5_status,
    # help
    "help": _help, "帮助": _help, "-h": _help, "--help": _help,
}
