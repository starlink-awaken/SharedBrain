"""System status & identity command handlers.

Commands: status, whoami, health, hygiene, capability, v5_status, help
"""

import os
import subprocess

_HELP_TEXT = """
\033[1m🧠 SharedBrain CLI v5.4 — 命令速查表\033[0m
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

\033[1m【身份 & 状态】\033[0m
  status        系统总览 (层级、成熟度、合规性)
  v5_status     V5 主权沙箱状态 (EU余额、Resonance Wave)
  whoami        当前身份 & Trust Circle
  capability    已实现能力清单 v5.4 (加 --all 显示全部 15 项)

\033[1m【健康 & 安全】\033[0m
  health        治理健康报告 (命名/结构违规统计)
  immune        手动全库安全扫描 (antibody.py · 凭据泄露/恶意代码)
  hygiene       认知噪声检查 (冗余/孤立片段)
  heal <id>     修复隔离事件 (需要 event_id)
  sudo <l> [s]  特权提升执行 (layer=L2, seconds=300)

\033[1m【治理 & 审计】\033[0m
  check         治理合规检查 (frontmatter/命名/结构)
  audit         一致性审计 (跨层级引用)
  synapse       突触持久化 + 治理检查 (双输出)
  sync          治理同步 (更新追踪文件)

\033[1m【提案驱动开发 PDD — RFC-020】\033[0m
  pdd-status [active|draft|all]   RFC 仪表盘 (HIVE_CORE.db SSOT)
  propose <标题> [--type RFC] [--layer L4]  新建提案 (自动分配 ID)
  close <RFC-ID>                  关闭提案 (校验任务完成 + 写复盘存根)

\033[1m【RFC 生命周期管理 — RFC Intelligence Fabric】\033[0m
  rfc                     RFC 全局看板 (按 Strategy 分组)
  rfc list [--status S]   按状态筛选 RFC 列表
  rfc show <RFC-ID>       360° 详情 (frontmatter + 任务 + 事件 + 复盘)
  rfc deps <RFC-ID>       依赖树 (ASCII)
  rfc approve <RFC-ID>    DRAFT → REVIEW (触发 Council 辩论)
  rfc promote <RFC-ID>    REVIEW → ACTIVE
  rfc start <RFC-ID>      ACTIVE → EXECUTING
  rfc complete <RFC-ID>   EXECUTING → DONE (写复盘 + MemRL + SkillForge)
  rfc cancel <RFC-ID>     → CANCELLED
  rfc stats [--by-strategy] [--by-pack]   统计分析
  rfc refresh             重建 HIVE_CORE.db 索引
  tasks refresh           重建 global-todo.md

\033[1m【知识 & 检索】\033[0m
  find <q>      全文内部知识搜索
  recall <q>    向量记忆召回 (SQLite 后端)
  recap [n]     最近 n 条事件回放 (默认 10)
  symbol <q>    代码符号检索 (函数/类定义)
  context <p>   文件/目录速览 (token 高效摘要)

\033[1m【记忆 & 学习】\033[0m
  learn <id> <content>        持久化学习片段
  think <text>                缓冲思考 (脉冲下次持久化)
  dream                       手动触发知识整合 (dreaming-mode.py)
  sync-mind <tid> [payload]   思维状态快照 / 认知接力

  qmd index                   QMD 存储统计
  qmd get <id> [seg]          获取节点 (可选指定段落)
  qmd search <tag>            按标签搜索

  memrl intent <desc> <goal>          捕获意图
  memrl exp <id> <act> <res> <fb>     记录经验 (action/result/feedback)
  memrl gene <id>                     从高质量经验蒸馏基因
  memrl utility <id>                  查询意图效用分数

  offline sync                同步离线待处理操作
  offline cache get <k>       读取缓存条目
  offline cache set <k> <v>   写入缓存条目

\033[1m【执行 & 流程】\033[0m
  ask <q>       注入查询 (LLM Router · 结果在 09-output)
  code <plan>   受控代码执行 (ILS 沙箱)
  flow <sop>    执行 SOP 流程 (如: flow neuroflow)
  complete [id] 完成任务并结算效用分数

\033[1m【演化 & 可视化】\033[0m
  evolve              触发 9 步成熟度演化周期 (SOP-032)
  metabolize          AMP 代谢 (消化待处理思考 · tri-stage 过滤)
  visualize           生成系统相干图 (matrix_graph.mmd)
  gcpp                共振传播 — 扫描变更并更新各层 INDEX.md

\033[1m【系统总线】\033[0m
  bus <type> <payload>   向 EventBus 注入消息 (phase3/bus)
  dashboard              启动全景可视化面板 (TUI · Bun)

\033[1m【自主 Hive 脉冲订阅器 (需手动启用)】\033[0m
  Ring 4 · ImmuneSubscriber (RFC-032)
    每 6 脉冲自动扫描 l0_audit.db → 07-memory/08-cache/threat_overlay.json
    状态: CLEAN / WARN (1-5次违规) / CRITICAL (>5次)
  Ring 5 · DreamingSubscriber (RFC-033)
    每 4 脉冲自动整合知识 → 07-memory/09-audit/dream_reports/
    扫描: 过期 Gene · 孤立 RFC · 缓存膨胀
  [启用: 在 pulse_engine.py subscribers 列表中添加订阅器实例]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
提示: 多数命令支持中文别名 — ask=提问  find=检索  status=状态
      propose=提案  close=关闭  immune=免疫  dream=梦境  evolve=进化
      rfc=提案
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

# ── Evolution & Visualization (New) ───────────────────────────────

def _run_script(script_name, args, ctx):
    # Search in multiple locations
    paths = [
        ctx['root'] / "10-support/01-scripts" / script_name,
        ctx['root'] / "08-infrastructure/02-systems/cortex" / script_name,
        ctx['root'] / "08-infrastructure/02-systems/evolution" / script_name
    ]

    script_path = None
    for p in paths:
        if p.exists():
            script_path = p
            break

    if not script_path:
        return f"Error: Script not found: {script_name}"

    cmd = [os.sys.executable, str(script_path)] + args
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
        return result.stdout + result.stderr
    except Exception as e:
        return f"Execution Error: {e}"

def _evolve(args, ctx):
    """brain evolve (Trigger SOP-032 Evolution)"""
    return _run_script("evolution-engine.py", args, ctx)

def _metabolize(args, ctx):
    """brain metabolize (AMP Metabolism)"""
    return _run_script("metabolism.py", args, ctx)

def _visualize(args, ctx):
    """brain visualize (Matrix Visualization)"""
    return _run_script("visual-prism.py", args, ctx)

# ──────────────────────────────────────────────────────────────────

def _identity(args, ctx):
    if not args:
        return "Usage: identity <worker-id> [--persist]"
    worker_id = args[0]
    persist = "--persist" in args
    return ctx['bridge'].identity(worker_id, persist)


SYSTEM_COMMANDS = {
    # identity / worker switch
    "identity": _identity, "身份切换": _identity, "worker": _identity,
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
    # Evolution
    "evolve": _evolve, "进化": _evolve,
    "metabolize": _metabolize, "代谢": _metabolize,
    "visualize": _visualize, "可视化": _visualize,
    # help
    "help": _help, "帮助": _help, "-h": _help, "--help": _help,
}
