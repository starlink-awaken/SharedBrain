# RFC Review Feedback Template

> **RFC**: {RFC_Link}
> **Reviewer**: @{Worker_ID}
> **Date**: {YYYY-MM-DD}
> **Verdict**: {APPROVE | APPROVE_WITH_CONDITIONS | REQUEST_CHANGES | REJECT}

---

## 1. 总体评价 (General Assessment)
*一段话总结你的观点。方向是否正确？设计是否合理？*

**评分 (Scoring)**:
- [ ] ✅ **PASS** (无 Critical 问题)
- [ ] ⚠️ **CONDITIONAL** (需满足强制条件)
- [ ] ❌ **FAIL** (存在 Critical/Blocker 问题)

## 2. 审议清单检查 (Checklist Verification)

### 1. 🏛️ 架构一致性
- [ ] 符合 3RA 原则
- [ ] 符合 Ring Protection
- [ ] 无过度设计

### 2. ⚖️ 治理合规性
- [ ] GovernanceOps (O-1 ~ O-7) 完整
- [ ] RACI 清晰

### 3. 🛡️ 安全与隐私
- [ ] 最小权限原则
- [ ] 无数据泄露风险

### 4. ⚡ 性能与成本
- [ ] Token/资源预算合理
- [ ] 无显著延迟引入

### 5. 🔭 可观测性
- [ ] 定义了关键指标
- [ ] 日志记录充分

### 6. 🧪 测试与质量
- [ ] 有测试计划
- [ ] 有回滚方案

### 7. 🧠 体验与文档
- [ ] 文档清晰
- [ ] 向后兼容

## 3. 详细意见 (Detailed Comments)

### 🔴 MANDATORY CONDITIONS (强制条件 / BLOCKERS)
*必须解决才能通过的问题。通常涉及架构缺陷、治理缺失或重大风险。*
1. **M-1**: ...
2. **M-2**: ...

### 🟡 ADVISORY SUGGESTIONS (建议 / NITS)
*建议改进，但不阻碍通过。通常涉及格式、拼写、非关键优化。*
1. ...

## 4. 结论 (Conclusion)
*最终建议和下一步行动。*
