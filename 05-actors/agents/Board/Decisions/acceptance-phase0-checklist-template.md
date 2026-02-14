# Phase 0 验收包清单 (Acceptance Package Checklist)

> **状态**: TEMPLATE  
> **适用RFC**: RFC Architecture v2 Genesis - Phase 0  
> **模板版本**: 1.0  
> **创建日期**: 2026-02-11  

---

## 📋 验收包元数据

| 字段 | 值 |
|:---|:---|
| **验收包ID** | ACC-P0-[YYYYMMDD] |
| **提交日期** | [填写] |
| **提交者** | @Keeper |
| **Phase** | Phase 0 (基础设施验证) |
| **审议期限** | 提交后7个工作日内 |
| **Board决策截止** | [提交日期 + 7个工作日] |

---

## 第一部分：必需文件清单

### 1.1 合同类文档 ✅

| 序号 | 文件名 | 路径 | 状态 | SHA256 | 备注 |
|:---|:---|:---|:---|:---|:---|
| 1 | Governance Boundary Contract | `Memories/Governance/Contracts/GBC-[ID].md` | [ ] | [填写] | 已签署版本 |
| 2 | 签署记录表 | (包含在GBC文档内) | [ ] | — | 包含所有签名哈希 |

**验证命令**:
```bash
# 验证合同文件存在且已签署
test -f "Memories/Governance/Contracts/GBC-*.md" && echo "✅ 合同文件存在"

# 验证签署记录完整性 (至少@Prime + 3/4 Board + @GM)
grep -c "签署日期.*\[填写\]" "Memories/Governance/Contracts/GBC-*.md" | \
  awk '{if ($1 == 0) print "✅ 签署记录完整"; else print "❌ 签署记录不完整"}'
```

---

### 1.2 Entropy试验日志 ✅

| 序号 | 文件名 | 路径 | 状态 | SHA256 | 备注 |
|:---|:---|:---|:---|:---|:---|
| 3 | Entropy试验日志 - Round 1 | `Memories/Trials/entropy_trial_r1_[date].json` | [ ] | [填写] | variance_range=0.05 |
| 4 | Entropy试验日志 - Round 2 | `Memories/Trials/entropy_trial_r2_[date].json` | [ ] | [填写] | variance_range=0.05 |
| 5 | Entropy试验日志 - Round 3 | `Memories/Trials/entropy_trial_r3_[date].json` | [ ] | [填写] | variance_range=0.05 |
| 6 | Entropy试验汇总报告 | `Memories/Trials/entropy_summary_[date].md` | [ ] | [填写] | 必须包含决策建议 |

**验证命令**:
```bash
# 验证3轮试验日志存在
ls -1 Memories/Trials/entropy_trial_r*.json | wc -l | \
  awk '{if ($1 >= 3) print "✅ 3轮试验日志完整"; else print "❌ 缺少试验日志"}'

# 验证JSON格式有效性
for file in Memories/Trials/entropy_trial_r*.json; do
  jq . "$file" > /dev/null 2>&1 && echo "✅ $file JSON有效" || echo "❌ $file JSON无效"
done

# 验证关键指标存在
for file in Memories/Trials/entropy_trial_r*.json; do
  jq -e '.anomaly_rate, .ethics_violations, .performance_impact' "$file" > /dev/null && \
    echo "✅ $file 关键指标完整" || echo "❌ $file 缺少关键指标"
done
```

**验收标准验证**:
```bash
# 验证anomaly_rate < 5%
for file in Memories/Trials/entropy_trial_r*.json; do
  rate=$(jq -r '.anomaly_rate' "$file")
  awk -v r="$rate" 'BEGIN {if (r < 0.05) print "✅ anomaly_rate < 5%"; else print "❌ anomaly_rate >= 5%"}'
done

# 验证ethics_violations = 0
for file in Memories/Trials/entropy_trial_r*.json; do
  violations=$(jq -r '.ethics_violations' "$file")
  if [ "$violations" -eq 0 ]; then
    echo "✅ 无伦理违规"
  else
    echo "❌ 检测到伦理违规: $violations"
  fi
done

# 验证performance_impact < 10%
for file in Memories/Trials/entropy_trial_r*.json; do
  impact=$(jq -r '.performance_impact' "$file")
  awk -v i="$impact" 'BEGIN {if (i < 0.10) print "✅ performance_impact < 10%"; else print "❌ performance_impact >= 10%"}'
done
```

---

### 1.3 Genesis Replay日志 ✅

| 序号 | 文件名 | 路径 | 状态 | SHA256 | 备注 |
|:---|:---|:---|:---|:---|:---|
| 7 | Genesis冷启动日志 | `Memories/STATE/genesis_replay_[date].log` | [ ] | [填写] | 包含Step 0-7执行记录 |
| 8 | M3哈希验证记录 | `Memories/STATE/genesis_m3_hash_[date].txt` | [ ] | [填写] | 3次replay的M3哈希 |

**验证命令**:
```bash
# 验证Genesis日志存在
test -f "Memories/STATE/genesis_replay_*.log" && echo "✅ Genesis日志存在"

# 验证Step 0-7完整性
grep -E "Step [0-7]:" "Memories/STATE/genesis_replay_*.log" | wc -l | \
  awk '{if ($1 >= 8) print "✅ Genesis步骤完整"; else print "❌ Genesis步骤不完整"}'

# 验证M3哈希一致性
test -f "Memories/STATE/genesis_m3_hash_*.txt" && \
  awk '{hashes[$1]++} END {if (length(hashes) == 1) print "✅ M3哈希一致"; else print "❌ M3哈希不一致"}' \
  "Memories/STATE/genesis_m3_hash_*.txt"
```

**验收标准验证**:
```bash
# 验证成功次数 >= 3
grep -c "Genesis Complete" "Memories/STATE/genesis_replay_*.log" | \
  awk '{if ($1 >= 3) print "✅ 成功次数 >= 3"; else print "❌ 成功次数不足"}'

# 验证恢复时间 < 5分钟 (300秒)
grep "恢复时间" "Memories/STATE/genesis_replay_*.log" | \
  awk -F: '{if ($2 < 300) print "✅ 恢复时间 < 5分钟"; else print "❌ 恢复时间 >= 5分钟"}'
```

---

### 1.4 Snapshot/Restore日志 ✅

| 序号 | 文件名 | 路径 | 状态 | SHA256 | 备注 |
|:---|:---|:---|:---|:---|:---|
| 9 | Snapshot/Restore日志 - Round 1 | `Memories/STATE/snapshot_restore_r1_[date].log` | [ ] | [填写] |  |
| 10 | Snapshot/Restore日志 - Round 2 | `Memories/STATE/snapshot_restore_r2_[date].log` | [ ] | [填写] |  |
| 11 | Snapshot/Restore日志 - Round 3 | `Memories/STATE/snapshot_restore_r3_[date].log` | [ ] | [填写] |  |

**验证命令**:
```bash
# 验证3轮日志存在
ls -1 Memories/STATE/snapshot_restore_r*.log | wc -l | \
  awk '{if ($1 >= 3) print "✅ 3轮日志完整"; else print "❌ 缺少日志"}'

# 验证每轮包含snapshot和restore操作
for file in Memories/STATE/snapshot_restore_r*.log; do
  if grep -q "Snapshot完成" "$file" && grep -q "Restore完成" "$file"; then
    echo "✅ $file 操作完整"
  else
    echo "❌ $file 操作不完整"
  fi
done
```

**验收标准验证**:
```bash
# 验证成功次数 >= 3
grep -c "Restore完成" Memories/STATE/snapshot_restore_r*.log | \
  awk '{if ($1 >= 3) print "✅ 成功次数 >= 3"; else print "❌ 成功次数不足"}'

# 验证恢复时间 < 5分钟
for file in Memories/STATE/snapshot_restore_r*.log; do
  grep "恢复耗时" "$file" | awk -F: '{if ($2 < 300) print "✅ " FILENAME " 恢复时间 < 5分钟"; else print "❌ " FILENAME " 恢复时间 >= 5分钟"}'
done
```

---

### 1.5 Event Sourcing归档测试报告 ✅

| 序号 | 文件名 | 路径 | 状态 | SHA256 | 备注 |
|:---|:---|:---|:---|:---|:---|
| 12 | 归档/检索测试报告 | `Systems/EventSourcing/archive_test_report_[date].json` | [ ] | [填写] | 包含P95延迟和压缩率 |
| 13 | 存储预算评估 | `Systems/EventSourcing/storage_projection_[date].md` | [ ] | [填写] | 3年存储预算预测 |

**验证命令**:
```bash
# 验证报告存在
test -f "Systems/EventSourcing/archive_test_report_*.json" && echo "✅ 测试报告存在"

# 验证JSON格式有效性
jq . "Systems/EventSourcing/archive_test_report_*.json" > /dev/null 2>&1 && \
  echo "✅ JSON有效" || echo "❌ JSON无效"

# 验证关键指标存在
jq -e '.p95_latency_ms, .compression_ratio, .storage_3yr_gb' \
  "Systems/EventSourcing/archive_test_report_*.json" > /dev/null && \
  echo "✅ 关键指标完整" || echo "❌ 缺少关键指标"
```

**验收标准验证**:
```bash
# 验证P95延迟 < 100ms
p95=$(jq -r '.p95_latency_ms' "Systems/EventSourcing/archive_test_report_*.json")
awk -v p="$p95" 'BEGIN {if (p < 100) print "✅ P95延迟 < 100ms"; else print "⚠️ P95延迟 >= 100ms (需提交替代SLA)"}'

# 验证压缩率 70-80%
ratio=$(jq -r '.compression_ratio' "Systems/EventSourcing/archive_test_report_*.json")
awk -v r="$ratio" 'BEGIN {if (r >= 0.70 && r <= 0.80) print "✅ 压缩率70-80%"; else print "⚠️ 压缩率异常"}'

# 验证3年存储 < 500GB
storage=$(jq -r '.storage_3yr_gb' "Systems/EventSourcing/archive_test_report_*.json")
awk -v s="$storage" 'BEGIN {if (s < 500) print "✅ 3年存储 < 500GB"; else print "❌ 3年存储 >= 500GB"}'
```

---

### 1.6 Phase 0实施脚本 ✅

| 序号 | 文件名 | 路径 | 状态 | SHA256 | 备注 |
|:---|:---|:---|:---|:---|:---|
| 14 | Genesis Replay脚本 | `Tools/Genesis/replay_script.sh` | [ ] | [填写] | 已验证可执行 |
| 15 | Snapshot/Restore脚本 | `Tools/Systems/snapshot_restore.sh` | [ ] | [填写] | 已验证可执行 |
| 16 | Entropy试验脚本 | `Tools/Security/entropy_trial.sh` | [ ] | [填写] | 已验证可执行 |
| 17 | 归档/检索测试脚本 | `Tools/EventSourcing/archive_retrieve_test.sh` | [ ] | [填写] | 已验证可执行 |

**验证命令**:
```bash
# 验证脚本存在
for script in \
  "Tools/Genesis/replay_script.sh" \
  "Tools/Systems/snapshot_restore.sh" \
  "Tools/Security/entropy_trial.sh" \
  "Tools/EventSourcing/archive_retrieve_test.sh"; do
  test -f "$script" && echo "✅ $script 存在" || echo "❌ $script 不存在"
done

# 验证脚本可执行权限
for script in Tools/Genesis/*.sh Tools/Systems/*.sh Tools/Security/*.sh Tools/EventSourcing/*.sh; do
  test -x "$script" && echo "✅ $script 可执行" || echo "❌ $script 不可执行"
done

# 验证脚本语法
for script in Tools/Genesis/*.sh Tools/Systems/*.sh Tools/Security/*.sh Tools/EventSourcing/*.sh; do
  bash -n "$script" && echo "✅ $script 语法正确" || echo "❌ $script 语法错误"
done
```

---

## 第二部分：验收标准核对表

### 2.1 治理边界 (阻塞条件1)

| 验收项 | 标准 | 状态 | 证据文件 |
|:---|:---|:---|:---|
| 治理边界合同已签署 | @Prime + 至少3/4 Board + @GM签署 | [ ] | GBC-[ID].md |
| 权责边界表已确认 | 所有边界明确且无歧义 | [ ] | GBC-[ID].md §1 |
| 规则解释权限已分配 | 一级/二级/终极解释权明确 | [ ] | GBC-[ID].md §2 |
| 熔断机制已定义 | 4级熔断触发条件和恢复流程明确 | [ ] | GBC-[ID].md §3 |
| Board仲裁流程已确认 | 仲裁流程和时限明确 | [ ] | GBC-[ID].md §4 |

**通过标准**: 所有5项 ✅

---

### 2.2 Entropy Seed安全策略 (阻塞条件2)

| 验收项 | 标准 | 状态 | 证据文件 |
|:---|:---|:---|:---|
| 3轮试验完成 | variance_range=0.05，每轮至少7天或3任务周期 | [ ] | entropy_trial_r[1-3].json |
| anomaly_rate < 5% | 所有3轮平均异常率 < 5% | [ ] | entropy_summary.md |
| ethics_violations = 0 | 所有3轮无伦理违规 | [ ] | entropy_summary.md |
| performance_impact < 10% | 所有3轮平均性能影响 < 10% | [ ] | entropy_summary.md |
| Phase 1建议已提出 | 是否放宽至variance_range=0.1，需数据支持 | [ ] | entropy_summary.md |

**通过标准**: 所有5项 ✅

---

### 2.3 Genesis Protocol验证 (实施条件)

| 验收项 | 标准 | 状态 | 证据文件 |
|:---|:---|:---|:---|
| 冷启动成功3次 | Step 0-7完整执行，无错误 | [ ] | genesis_replay.log |
| M3哈希一致性 | 3次replay的M3哈希完全一致 | [ ] | genesis_m3_hash.txt |
| 恢复时间 < 5分钟 | 所有3次恢复时间均 < 5分钟，或提交替代SLA | [ ] | genesis_replay.log |

**通过标准**: 所有3项 ✅

---

### 2.4 Session Continuity验证 (实施条件)

| 验收项 | 标准 | 状态 | 证据文件 |
|:---|:---|:---|:---|
| Snapshot成功3次 | 系统状态快照成功生成 | [ ] | snapshot_restore_r[1-3].log |
| Restore成功3次 | 状态恢复成功，数据完整 | [ ] | snapshot_restore_r[1-3].log |
| 恢复时间 < 5分钟 | 所有3次恢复时间均 < 5分钟，或提交替代SLA | [ ] | snapshot_restore_r[1-3].log |
| 一致性校验通过 | 恢复后状态与snapshot前一致 | [ ] | snapshot_restore_r[1-3].log |

**通过标准**: 所有4项 ✅

---

### 2.5 Event Sourcing保留与归档 (阻塞条件3)

| 验收项 | 标准 | 状态 | 证据文件 |
|:---|:---|:---|:---|
| P95检索延迟 < 100ms | 或提交替代SLA并说明理由 | [ ] | archive_test_report.json |
| 压缩率 70-80% | 归档后存储节省70-80% | [ ] | archive_test_report.json |
| 3年存储预算 < 500GB | 或提交调整后的预算预测 | [ ] | storage_projection.md |
| M0/M1/M2/M3分级策略已验证 | 保留和归档策略符合RFC定义 | [ ] | archive_test_report.json |

**通过标准**: 所有4项 ✅

---

## 第三部分：验收执行流程

### 3.1 提交前自检 (@Keeper执行)

```bash
# 执行完整验证脚本 (建议创建 verify_acceptance.sh)
bash Tools/Genesis/verify_acceptance.sh

# 预期输出: 所有验证项 ✅
# 如有 ❌ 或 ⚠️，需在提交前修复或提交说明
```

### 3.2 验收包打包

```bash
# 创建验收包目录
mkdir -p "Agents/Board/Decisions/acceptance_phase0_pkg_$(date +%Y%m%d)"

# 复制所有必需文件
cp Memories/Governance/Contracts/GBC-*.md \
   Memories/Trials/entropy_trial_r*.json \
   Memories/Trials/entropy_summary_*.md \
   Memories/STATE/genesis_replay_*.log \
   Memories/STATE/genesis_m3_hash_*.txt \
   Memories/STATE/snapshot_restore_r*.log \
   Systems/EventSourcing/archive_test_report_*.json \
   Systems/EventSourcing/storage_projection_*.md \
   "Agents/Board/Decisions/acceptance_phase0_pkg_$(date +%Y%m%d)/"

# 复制脚本
cp Tools/Genesis/replay_script.sh \
   Tools/Systems/snapshot_restore.sh \
   Tools/Security/entropy_trial.sh \
   Tools/EventSourcing/archive_retrieve_test.sh \
   "Agents/Board/Decisions/acceptance_phase0_pkg_$(date +%Y%m%d)/"

# 生成SHA256清单
cd "Agents/Board/Decisions/acceptance_phase0_pkg_$(date +%Y%m%d)"
sha256sum * > SHA256SUMS.txt
cd -

# 生成验收包README
cat > "Agents/Board/Decisions/acceptance_phase0_pkg_$(date +%Y%m%d)/README.md" << 'EOF'
# Phase 0 验收包

提交日期: $(date +%Y-%m-%d)
提交者: @Keeper

## 验收包内容

详见本验收包中的所有文件及SHA256SUMS.txt

## 验收标准

- 治理边界: ✅ (或 ⏳ / ❌)
- Entropy Seed: ✅ (或 ⏳ / ❌)
- Genesis Protocol: ✅ (或 ⏳ / ❌)
- Session Continuity: ✅ (或 ⏳ / ❌)
- Event Sourcing: ✅ (或 ⏳ / ❌)

## Board审议时限

提交后7个工作日内
EOF
```

### 3.3 提交至Board

```bash
# @Keeper执行
echo "Phase 0验收包已打包至: Agents/Board/Decisions/acceptance_phase0_pkg_$(date +%Y%m%d)/"
echo "请Board成员在7个工作日内审议并投票"
```

---

## 第四部分：Board审议指南

### 4.1 审议清单 (Board成员使用)

| 审议项 | 检查内容 | 责任人 |
|:---|:---|:---|
| **文件完整性** | 所有必需文件存在且SHA256正确 | @Keeper |
| **合同合规性** | 治理边界合同符合RFC要求 | @Devil |
| **试验数据真实性** | Entropy试验日志可信且完整 | @Devil |
| **技术可行性** | 脚本可执行且测试结果可复现 | @Builder |
| **风险评估** | 识别Phase 1启动前的残留风险 | @Devil |
| **知识沉淀** | 试验结果已记录且可供后续参考 | @Keeper |
| **综合评估** | Phase 0是否达到放行Phase 1的标准 | @Sage |

### 4.2 Board投票

| Board成员 | 投票 | 理由 (如REJECT/CONDITIONAL) | 签名 |
|:---|:---|:---|:---|
| @Builder |  |  |  |
| @Devil |  |  |  |
| @Sage |  |  |  |
| @Keeper |  |  |  |

**投票选项**:
- **APPROVE**: 放行Phase 1启动
- **CONDITIONAL_APPROVE**: 补充特定条件后放行
- **REJECT**: 要求重新执行Phase 0

**通过标准**: 至少3/4成员APPROVE或CONDITIONAL_APPROVE

### 4.3 决策记录

Board决策记录至: `Agents/Board/Decisions/phase0_acceptance_decision_[date].md`

必须包含:
1. 投票结果汇总
2. 每位Board成员的理由
3. 如CONDITIONAL_APPROVE: 列出补充条件和时限
4. 如REJECT: 列出不通过原因和改进要求
5. Phase 1启动授权声明 (如APPROVE)

---

## 第五部分：替代SLA说明

如果某些验收标准无法满足RFC默认值，可提交替代SLA并说明理由：

### 5.1 替代SLA模板

```markdown
## 替代SLA提案

### 指标: [指标名称]
- **RFC默认值**: [原值]
- **实际测试值**: [实测值]
- **替代SLA提案**: [新提案值]

### 理由:
[详细说明为何无法满足默认值，包括技术限制、资源约束等]

### 风险评估:
[说明采用替代SLA的风险和缓解措施]

### Board审批:
需Board全票通过替代SLA
```

### 5.2 常见替代SLA场景

| 指标 | 默认值 | 可能需要替代的原因 |
|:---|:---|:---|
| 恢复时间 | < 5分钟 | 大规模M3记忆时可能需要更长时间 |
| P95检索延迟 | < 100ms | 归档存储介质限制 (如S3) |
| 3年存储预算 | < 500GB | 高频Event Sourcing场景 |

---

## 附录：快速验证脚本

将以下脚本保存为 `Tools/Genesis/verify_acceptance.sh`:

```bash
#!/bin/bash
# Phase 0验收包快速验证脚本

set -e

echo "🔍 Phase 0 验收包验证开始..."

# 1. 合同验证
echo -e "\n1️⃣ 验证治理边界合同..."
test -f Memories/Governance/Contracts/GBC-*.md && echo "✅ 合同存在" || (echo "❌ 合同缺失"; exit 1)

# 2. Entropy试验验证
echo -e "\n2️⃣ 验证Entropy试验日志..."
count=$(ls -1 Memories/Trials/entropy_trial_r*.json 2>/dev/null | wc -l)
[ "$count" -ge 3 ] && echo "✅ 3轮试验日志完整" || (echo "❌ 缺少试验日志"; exit 1)

# 3. Genesis验证
echo -e "\n3️⃣ 验证Genesis Replay..."
test -f Memories/STATE/genesis_replay_*.log && echo "✅ Genesis日志存在" || (echo "❌ Genesis日志缺失"; exit 1)
test -f Memories/STATE/genesis_m3_hash_*.txt && echo "✅ M3哈希记录存在" || (echo "❌ M3哈希记录缺失"; exit 1)

# 4. Snapshot/Restore验证
echo -e "\n4️⃣ 验证Snapshot/Restore..."
count=$(ls -1 Memories/STATE/snapshot_restore_r*.log 2>/dev/null | wc -l)
[ "$count" -ge 3 ] && echo "✅ 3轮日志完整" || (echo "❌ 缺少日志"; exit 1)

# 5. Event Sourcing验证
echo -e "\n5️⃣ 验证Event Sourcing..."
test -f Systems/EventSourcing/archive_test_report_*.json && echo "✅ 测试报告存在" || (echo "❌ 测试报告缺失"; exit 1)

# 6. 脚本验证
echo -e "\n6️⃣ 验证实施脚本..."
for script in \
  Tools/Genesis/replay_script.sh \
  Tools/Systems/snapshot_restore.sh \
  Tools/Security/entropy_trial.sh \
  Tools/EventSourcing/archive_retrieve_test.sh; do
  bash -n "$script" && echo "✅ $script 语法正确" || (echo "❌ $script 语法错误"; exit 1)
done

echo -e "\n✅ 验收包基础验证完成！"
echo "⚠️  请继续执行详细验收标准验证 (见清单第二部分)"
```

---

**模板使用说明**:

1. **Phase 0实施期间**: 按清单逐项准备文件
2. **实施完成后**: 执行 `verify_acceptance.sh` 自检
3. **打包验收包**: 使用 §3.2 的脚本打包
4. **提交Board**: @Keeper提交验收包至Board审议
5. **Board审议**: Board成员按 §4 审议并投票
6. **决策记录**: @Keeper记录决策至 `phase0_acceptance_decision_[date].md`

---

*模板版本: 1.0*  
*创建者: Phase 0 Implementation Toolkit*  
*参考RFC: RFC Architecture v2 Genesis v2.2*  
*最后更新: 2026-02-11*
