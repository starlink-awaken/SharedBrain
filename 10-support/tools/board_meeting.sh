#!/bin/bash

# =============================================================================
# SharedBrain Protocol Orchestrator
# =============================================================================
# 用途：Protocol执行管理器，支持R/A/B/C/D/H协议的启动、执行、归档
# 触发：用户发起议题时
# 输出：Protocol产出存入对应目录
# =============================================================================

set -euo pipefail

# --- 配置 ---
SHARED_BRAIN_PATH="${SHARED_BRAIN_PATH:-$HOME/SharedBrain}"
ACTIVE_SPRINT_FILE="$SHARED_BRAIN_PATH/Active_Sprint.md"
MEMORIES_DIR="$SHARED_BRAIN_PATH/Memories"
KNOWLEDGE_DIR="$SHARED_BRAIN_PATH/Memories/Knowledge"
LEARNINGS_DIR="$SHARED_BRAIN_PATH/Memories/Learnings"
PROTOCOLS_DIR="$SHARED_BRAIN_PATH/Protocols"
TIMESTAMP=$(date +%Y%m%d-%H%M%S)

# --- 颜色输出 ---
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
BOLD='\033[1m'
NC='\033[0m' # No Color

# --- 日志函数 ---
log_header() {
    echo -e "\n${BOLD}${MAGENTA}════════════════════════════════════════════════════════════${NC}"
    echo -e "${BOLD}${MAGENTA}  $1${NC}"
    echo -e "${BOLD}${MAGENTA}════════════════════════════════════════════════════════════${NC}\n"
}

log_protocol() {
    echo -e "${CYAN}[🏛️ BOARD]${NC} $1"
}

log_info() {
    echo -e "${BLUE}[ℹ️]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[✓]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

log_error() {
    echo -e "${RED}[✗]${NC} $1"
}

log_step() {
    echo -e "${BOLD}${CYAN}▸ $1${NC}"
}

# --- 帮助函数 ---
usage() {
    cat << EOF
${BOLD}SharedBrain Protocol Orchestrator${NC}

用法: board_meeting.sh <command> [选项]

${BOLD}命令:${NC}
  start <protocol> [topic]    启动新的Protocol
  status                       显示当前状态
  list                         列出所有Protocol
  help                         显示帮助

${BOLD}Protocols:${NC}
  R  Research     调研协议 - 为决策提供数据基础
  A  Deep-Dive   深度决策 - 战略级问题多角色博弈
  B  Sprint      快速迭代 - 战术级问题快速决策
  C  Review      复盘     - 周期性审查与经验沉淀
  D  Etch        刻蚀     - 非结构化知识转结构化
  H  Heartbeat   状态对齐 - 多轮对话后的状态同步

${BOLD}示例:${NC}
  board_meeting.sh start R "AI Agent架构设计"
  board_meeting.sh start B "实现用户认证功能"
  board_meeting.sh status
  board_meeting.sh list

${BOLD}协议规则:${NC}
  1. Protocol A/B 启动前必须先执行 Protocol R
  2. Protocol C 应在每个Sprint结束时执行
  3. Protocol H 应在每3-5轮对话后自动触发

更多信息请参阅: $PROTOCOLS_DIR/README.md
EOF
    exit 0
}

# --- 状态函数 ---
show_status() {
    log_header "SharedBrain 当前状态"

    # 检查Active_Sprint
    if [ -f "$ACTIVE_SPRINT_FILE" ]; then
        log_info "当前活跃Sprint:"
        echo ""
        cat "$ACTIVE_SPRINT_FILE"
    else
        log_warning "暂无活跃Sprint"
    fi

    # 统计信息
    echo ""
    log_info "统计信息:"

    # Memories统计
    local memories_count
    memories_count=$(find "$MEMORIES_DIR" -name "*.md" 2>/dev/null | wc -l | tr -d ' ')
    log_info "  Memories: $memories_count 个文件"

    # Knowledge统计
    if [ -d "$KNOWLEDGE_DIR" ]; then
        local knowledge_count
        knowledge_count=$(find "$KNOWLEDGE_DIR" -name "*.md" 2>/dev/null | wc -l | tr -d ' ')
        log_info "  Knowledge: $knowledge_count 个文件"
    fi

    # Learnings统计
    if [ -d "$LEARNINGS_DIR" ]; then
        local learnings_count
        learnings_count=$(find "$LEARNINGS_DIR" -name "*.md" 2>/dev/null | wc -l | tr -d ' ')
        log_info "  Learnings: $learnings_count 个文件"
    fi
}

# --- 列表函数 ---
list_protocols() {
    log_header "Protocol 历史记录"

    log_info "Recent Research:"
    if [ -d "$KNOWLEDGE_DIR" ]; then
        find "$KNOWLEDGE_DIR" -name "research_*.md" -type f -printf "  %f\n" 2>/dev/null | tail -5
    fi

    log_info "\nRecent Decisions:"
    if [ -d "$MEMORIES_DIR" ]; then
        find "$MEMORIES_DIR" -name "*decision*.md" -o -name "*protocol*.md" -type f -printf "  %f\n" 2>/dev/null | tail -5
    fi

    log_info "\nLearnings:"
    if [ -d "$LEARNINGS_DIR" ]; then
        find "$LEARNINGS_DIR" -name "*.md" -type f -printf "  %f\n" 2>/dev/null | tail -5
    fi
}

# --- Protocol R: Research ---
run_protocol_r() {
    local topic="$1"
    local depth="${2:-medium}"

    log_header "Protocol R: Research (调研协议)"

    if [ -z "$topic" ]; then
        log_error "缺少研究主题"
        exit 1
    fi

    log_protocol "启动调研: $topic"
    log_protocol "深度: $depth"
    echo ""

    # 检查是否安装了research.sh
    if [ -f "$SHARED_BRAIN_PATH/Tools/research.sh" ]; then
        log_info "调用 research.sh 执行调研..."
        "$SHARED_BRAIN_PATH/Tools/research.sh" "$topic" "$depth"
    else
        log_warning "research.sh 未找到，手动创建调研报告"

        # 创建调研报告模板
        local sanitized_topic
        sanitized_topic=$(echo "$topic" | tr '[:upper:]' '[:lower:]' | tr ' ' '_' | tr -d '[:punct:]')
        local output_file="$KNOWLEDGE_DIR/research_${sanitized_topic}_${TIMESTAMP}.md"

        mkdir -p "$KNOWLEDGE_DIR"

        cat > "$output_file" << EOF
# 🔬 调研报告: $topic

**协议**: Protocol R (Research)
**深度**: $depth
**时间戳**: $TIMESTAMP
**状态**: 草稿

---

## 1. 研究目标

> $topic

## 2. 信息来源

### 2.1 官方文档
| 来源 | 链接 | 关键洞察 |
|:---|:---|:---|
| | | |

### 2.2 技术社区
| 来源 | 链接 | 关键洞察 |
|:---|:---|:---|
| | | |

## 3. 关键发现

### 3.1 共识点
- 社区普遍认为...

### 3.2 争议点
- 社区存在分歧...

### 3.3 未解问题
- 仍然没有明确答案...

## 4. 建议

### 4.1 短期行动
1.

### 4.2 长期考虑
1.

---

*Generated by Protocol R at $TIMESTAMP*
EOF

        log_success "调研模板已创建: $output_file"
    fi

    log_success "Protocol R 执行完成!"
    log_info "下一步: 使用 Protocol A 或 B 进行决策"
}

# --- Protocol B: Sprint ---
run_protocol_b() {
    local request="$1"

    log_header "Protocol B: Sprint (快速迭代)"

    if [ -z "$request" ]; then
        log_error "缺少需求描述"
        exit 1
    fi

    log_protocol "处理需求: $request"
    echo ""

    # 创建CheckList
    local sanitized_request
    sanitized_request=$(echo "$request" | tr '[:upper:]' '[:lower:]' | tr ' ' '_' | tr -d '[:punct:]')
    local checklist_file="$MEMORIES_DIR/checklist_${sanitized_request}_${TIMESTAMP}.md"

    mkdir -p "$MEMORIES_DIR"

    cat > "$checklist_file" << EOF
# ✅ CheckList: $request

**协议**: Protocol B (Sprint)
**时间戳**: $TIMESTAMP
**状态**: 待执行

---

## 需求描述

> $request

## 任务清单

### P0 - 阻塞项
- [ ] 任务1
- [ ] 任务2

### P1 - 高优先级
- [ ] 任务3
- [ ] 任务4

### P2 - 中优先级
- [ ] 任务5
- [ ] 任务6

### P3 - 低优先级
- [ ] 任务7
- [ ] 任务8

## 验收标准

- [ ] 标准1
- [ ] 标准2
- [ ] 标准3

## 备注

-

---

*Generated by Protocol B at $TIMESTAMP*
EOF

    log_success "CheckList 已创建: $checklist_file"
    log_info "建议: 依次执行每个任务，完成后打勾确认"
}

# --- Protocol A: Deep-Dive ---
run_protocol_a() {
    local topic="${1:-}"
    local research_file="${2:-}"

    log_header "Protocol A: Deep-Dive (深度决策)"

    if [ -z "$topic" ]; then
        log_error "缺少议题描述"
        echo ""
        echo "用法: board_meeting.sh start A <议题> [调研报告文件]"
        exit 1
    fi

    log_protocol "深度决策议题: $topic"
    echo ""

    # 检查调研报告
    if [ -n "$research_file" ] && [ -f "$research_file" ]; then
        log_success "找到调研报告: $research_file"
    elif [ -f "$PROTOCOLS_DIR/R-Research.md" ]; then
        log_info "参考调研协议: $PROTOCOLS_DIR/R-Research.md"
    fi

    echo ""
    log_info "Protocol A 执行流程:"
    log_step "1. Proposal (提案) - 明确议题"
    log_step "2. Divergence (发散) - Builder/Devil 对抗"
    log_step "3. Clarification (澄清) - Sage 追问"
    log_step "4. Convergence (收敛) - 决策输出"

    # 创建决策备忘录
    local sanitized_topic
    sanitized_topic=$(echo "$topic" | tr '[:upper:]' '[:lower:]' | tr ' ' '_' | tr -d '[:punct:]')
    local memo_file="$MEMORIES_DIR/decision_${sanitized_topic}_${TIMESTAMP}.md"

    mkdir -p "$MEMORIES_DIR"

    # 创建增强版决策备忘录
    cat > "$memo_file" << EOF
# 📋 决策备忘录: $topic

**协议**: Protocol A (Deep-Dive)
**时间戳**: $TIMESTAMP
**状态**: 进行中 🔄

---

## 议题描述

> $topic

## 调研数据

$([ -n "$research_file" ] && echo "参考: $research_file" || echo "*请引用 Protocol R 调研报告*")

## 1. Proposal (提案)

### 核心问题
- 问题本质是什么？
- 为什么现在需要决策？

### 约束条件
- 必须在XX时间内解决
- 预算限制：XXX
- 技术限制：XXX

### 成功标准
- 如何判断决策正确？
- 有哪些量化指标？

## 2. Divergence (发散) - Builder vs Devil

### Builder (执行视角) 🛠️

**核心观点**: [ Builder填写 ]

**执行优势**:
1. 优势1
2. 优势2

**风险提示**:
1. 风险1
2. 风险2

### Devil (批判视角) 😈

**核心质疑**: [ Devil填写 ]

**批判要点**:
1. 为什么这个方案可能失败？
2. 有什么被忽视的代价？
3. 有什么替代方案？

**历史教训**:
- 类似决策的历史结果
- 需要避免的陷阱

### 发散结论
- 方案A的优势: ...
- 方案B的优势: ...
- 关键分歧点: ...

## 3. Clarification (澄清) - Sage 追问 🧠

### 战略追问

**关于问题本身**:
1. "这个问题值得解决吗？"
2. "如果不做这个决策，后果是什么？"
3. "这个问题的一阶效应和二阶效应是什么？"

**关于方案**:
1. "方案的长期影响是什么？"
2. "这个方案是否可逆？"
3. "如果方案失败，恢复成本有多高？"

**关于执行**:
1. "谁有能力执行这个方案？"
2. "执行需要什么资源？"
3. "执行时间线是什么？"

### 澄清结论
- 问题确认: ...
- 关键假设: ...
- 信息缺口: ...

## 4. Convergence (收敛) - Sage 输出 🧙

### 决策建议

**推荐方案**: [ Sage填写 ]

**核心理由**:
1. 理由1
2. 理由2
3. 理由3

### 风险与缓解

| 风险 | 概率 | 影响 | 缓解措施 |
|:---|:---:|:---:|:---|
| 风险1 | 高/中/低 | 高/中/低 | 措施 |
| 风险2 | 高/中/低 | 高/中/低 | 措施 |

### 行动项

| 行动项 | 负责人 | 截止日期 | 优先级 |
|:---|:---|:---|:---|
| 行动1 | | | P0 |
| 行动2 | | | P1 |
| 行动3 | | | P2 |

### 后续跟踪

**复盘日期**: [ 建议2周后 ]
**评估指标**:
- 指标1
- 指标2

---

## 决策记录

| 日期 | 决策者 | 决策内容 | 备注 |
|:---|:---|:---|:---|
| $TIMESTAMP | $USER | $topic | 进行中 |

---

*Generated by Protocol A at $TIMESTAMP*
*参考: $PROTOCOLS_DIR/A-DeepDive.md*
EOF

    log_success "决策备忘录模板已创建: $memo_file"
    echo ""
    log_info "下一步: 请填写上述模板中的各方观点"
    log_info "完成填写后，使用 Protocol C 进行复盘"
}

# --- Protocol C: Review ---
run_protocol_c() {
    local sprint="${1:-}"

    log_header "Protocol C: Review (复盘)"

    log_protocol "执行周期复盘"
    echo ""

    # 获取上一个Sprint信息
    if [ -f "$ACTIVE_SPRINT_FILE" ]; then
        log_info "检测到活跃Sprint:"
        grep -E "^#|^\*\*" "$ACTIVE_SPRINT_FILE" 2>/dev/null | head -10 || true
    fi

    # 获取Git历史用于复盘
    local git_log=""
    if command -v git &> /dev/null && git rev-parse --git-dir &> /dev/null 2>&1; then
        git_log=$(git log --oneline -20 2>/dev/null || echo "- 无Git记录")
    else
        git_log="- 无Git记录"
    fi

    # 创建增强版复盘模板
    local review_file="$LEARNINGS_DIR/review_${TIMESTAMP}.md"

    mkdir -p "$LEARNINGS_DIR"

    cat > "$review_file" << EOF
# 📊 Sprint 复盘报告

**协议**: Protocol C (Review)
**时间戳**: $TIMESTAMP
**Sprint**: ${sprint:-上一个Sprint}

---

## 1. 回顾 (Retrospective)

### Sprint 目标回顾

**原定目标**:
-

**实际完成**:
-

**完成率**: XX%

### 任务完成情况

| 任务ID | 任务描述 | 状态 | 工时 |
|:---|:---|:---:|:---:|
| P-001 | 任务1 | ✅ | X小时 |
| P-002 | 任务2 | 🔄 | X小时 |
| P-003 | 任务3 | ❌ | X小时 |

### 质量指标

| 指标 | 目标 | 实际 | 差异 |
|:---|:---:|:---:|:---:|
| Sprint完成率 | ≥80% | XX% | ±X% |
| 代码质量(Shellcheck) | ≥9/10 | XX | ±X |
| 代码提交数 | - | XX | - |
| Bug数量 | ≤3 | XX | ±X |

### 产出清单

**代码产出**:
\`\`\`
$git_log
\`\`\`

**文档产出**:
- 文档1
- 文档2

## 2. 反思 (Reflection)

### 🏆 做得好 (Keep)

1. **亮点1**: [ 具体描述 ]
   - 为什么成功？
   - 如何复制？

2. **亮点2**: [ 具体描述 ]
   - 为什么成功？
   - 如何复制？

3. **亮点3**: [ 具体描述 ]

### 🔥 停止做 (Stop)

1. **问题1**: [ 具体描述 ]
   - 为什么是问题？
   - 如何避免？

2. **问题2**: [ 具体描述 ]

### 🚀 开始做 (Start)

1. **改进1**: [ 具体建议 ]
   - 预期效果
   - 实施步骤

2. **改进2**: [ 具体建议 ]

## 3. 分析 (Analysis)

### 根因分析

**成功因素**:
1. 因素1
2. 因素2

**失败因素**:
1. 因素1
2. 因素2

### 趋势分析

| 指标 | 上Sprint | 本Sprint | 趋势 |
|:---|:---:|:---:|:---|
| 完成率 | XX% | XX% | ↑/↓/→ |
| 代码质量 | XX | XX | ↑/↓/→ |
| 阻塞时间 | X小时 | X小时 | ↑/↓/→ |

## 4. 总结 (Summary)

### Learnings

| 学习项 | 类别 | 行动建议 |
|:---|:---|:---|
| 学习1 | 流程 | 保持/改进 |
| 学习2 | 技术 | 推广/避免 |

### 下Sprint建议

1. **优先级调整**: [ 具体建议 ]
2. **流程改进**: [ 具体建议 ]
3. **资源调配**: [ 具体建议 ]

### Action Items

| 行动项 | 负责人 | 截止日期 | 优先级 |
|:---|:---|:---|:---|
| 改进1 | | | P0 |
| 改进2 | | | P1 |

---

## 附录

### A. 完整Git Log

\`\`\`bash
$git_log
\`\`\`

### B. 代码质量报告

- Shellcheck分数: XX/100
- 测试覆盖率: XX%
- 文档覆盖率: XX%

---

*Generated by Protocol C at $TIMESTAMP*
*参考: $PROTOCOLS_DIR/C-Review.md*
EOF

    log_success "复盘模板已创建: $review_file"
    echo ""
    log_info "复盘步骤:"
    log_step "1. 填写 Sprint 目标回顾"
    log_step "2. 分析做得好/停止做/开始做"
    log_step "3. 提取 Learnings"
    log_step "4. 制定下Sprint改进建议"
    log_info ""
    log_warning "复盘完成后，将报告存入 Learnings/ 并更新 Sprint Report"
}

# --- Protocol D: Etch ---
run_protocol_d() {
    local source="${1:-未指定}"

    log_header "Protocol D: Etch (知识刻蚀)"
    log_info "源内容: $source"

    log_protocol "将知识结构化"
    echo ""

    log_warning "Protocol D 需要手动填写非结构化内容"
    log_info "参考模板: 请创建结构化文档存入 Knowledge/"
}

# --- Protocol H: Heartbeat ---
run_protocol_h() {
    log_header "Protocol H: Heartbeat (状态对齐)"

    log_protocol "执行状态同步"
    echo ""

    # 自动统计当前状态
    local memories_count=0
    local knowledge_count=0
    local learnings_count=0
    local decisions_count=0
    local checklists_count=0

    [ -d "$MEMORIES_DIR" ] && {
        memories_count=$(find "$MEMORIES_DIR" -name "*.md" 2>/dev/null | wc -l | tr -d ' ')
        checklists_count=$(find "$MEMORIES_DIR" -name "checklist_*.md" 2>/dev/null | wc -l | tr -d ' ')
        decisions_count=$(find "$MEMORIES_DIR" -name "decision_*.md" 2>/dev/null | wc -l | tr -d ' ')
    }
    [ -d "$KNOWLEDGE_DIR" ] && knowledge_count=$(find "$KNOWLEDGE_DIR" -name "*.md" 2>/dev/null | wc -l | tr -d ' ')
    [ -d "$LEARNINGS_DIR" ] && learnings_count=$(find "$LEARNINGS_DIR" -name "*.md" 2>/dev/null | wc -l | tr -d ' ')

    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    log_info "📊 当前状态统计"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    log_info "  📁 Memories:     $memories_count 个文件"
    log_info "     ├─ CheckLists: $checklists_count 个"
    log_info "     └─ Decisions:   $decisions_count 个"
    log_info "  📚 Knowledge:    $knowledge_count 个文件"
    log_info "  📖 Learnings:    $learnings_count 个文件"
    echo ""

    # 检查活跃Sprint
    if [ -f "$ACTIVE_SPRINT_FILE" ]; then
        log_info "🎯 活跃Sprint:"
        grep -E "^#|^\*\*(目标|状态)" "$ACTIVE_SPRINT_FILE" 2>/dev/null | head -5 || true
    else
        log_warning "⚠️ 暂无活跃Sprint"
    fi

    echo ""

    # 对话状态检查
    log_info "🔄 对话轮次状态:"
    log_step "✓ Protocol R 执行次数: $(find "$KNOWLEDGE_DIR" -name "research_*.md" 2>/dev/null | wc -l | tr -d ' ') 次"
    log_step "✓ Protocol B 执行次数: $checklists_count 次"
    log_step "✓ Protocol A 执行次数: $decisions_count 次"
    log_step "✓ Protocol C 执行次数: $(find "$LEARNINGS_DIR" -name "review_*.md" 2>/dev/null | wc -l | tr -d ' ') 次"

    echo ""
    log_info "💡 下一步建议:"
    echo ""
    echo "  ┌─────────────────────────────────────────────┐"
    echo "  │  1. 如果有新问题 → 先执行 Protocol R      │"
    echo "  │  2. 如果有决策 → 执行 Protocol A          │"
    echo "  │  3. 如果有任务 → 执行 Protocol B          │"
    echo "  │  4. 如果Sprint结束 → 执行 Protocol C    │"
    echo "  │  5. 每3-5轮 → 执行 Protocol H (当前)     │"
    echo "  └─────────────────────────────────────────────┘"

    echo ""
    log_success "状态同步完成 ✓"
    log_info "系统已对齐，可以继续下一轮对话"
}

# --- 主入口 ---
main() {
    local command="${1:-help}"
    shift || true

    echo -e "${BOLD}${BLUE}"
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║           🧠 SharedBrain Protocol Orchestrator            ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"

    case "$command" in
        help|--help|-h)
            usage
            ;;
        start)
            local protocol="${1:-}"
            shift || true
            case "$protocol" in
                R|r)
                    run_protocol_r "$@"
                    ;;
                A|a)
                    run_protocol_a "$@"
                    ;;
                B|b)
                    run_protocol_b "$@"
                    ;;
                C|c)
                    run_protocol_c
                    ;;
                D|d)
                    run_protocol_d "$@"
                    ;;
                H|h)
                    run_protocol_h
                    ;;
                *)
                    log_error "未知Protocol: $protocol"
                    log_info "支持的Protocol: R, A, B, C, D, H"
                    exit 1
                    ;;
            esac
            ;;
        status)
            show_status
            ;;
        list)
            list_protocols
            ;;
        *)
            log_error "未知命令: $command"
            usage
            ;;
    esac
}

main "$@"
