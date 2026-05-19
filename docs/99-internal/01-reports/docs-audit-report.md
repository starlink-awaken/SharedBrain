---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# 📋 Docs 文档体系审计报告

**生成时间**: 2026-03-21
**审计范围**: docs/ 目录下所有文档

---

## 📊 总体统计

| 指标 | 数量 |
|------|------|
| 总文档数 | 215+ |
| 活跃文档 | ~200 |
| 断链数量 | 20+ |
| 缺失 frontmatter | 15+ |
| 重复目录 | 3 对 |

---

## 📁 按目录审查结果

### 1. docs/00-overview/ (12 文件)

**状态**: ⚠️ 需修复

| 问题类型 | 数量 | 文件 |
|----------|------|------|
| 断链 | 6 | 01-product-overview.md, 02-quick-start.md |
| 重复内容 | 2 | 05-agents.md ↔ 03-contributing.md |
| 缺失 frontmatter | 2 | README.md, 50-documentation-status.md |

**建议**: 合并 05-agents.md 到 03-contributing.md

---

### 2. docs/20-architecture/ (22 文件)

**状态**: ⚠️ 需修复

| 问题类型 | 数量 | 文件 |
|----------|------|------|
| 断链 | 4 | 20-system-architecture.md (中文文件名) |
| 重复内容 | 2 | 26 ↔ 29 (Universal Synapse) |
| 缺失 frontmatter | 3 | protocols/README.md, rfcs/README.md |

**建议**: 修复 4 个中文链接

---

### 3. docs/30-user-guides/ (7 文件)

**状态**: ⚠️ 需修复

| 问题类型 | 数量 | 文件 |
|----------|------|------|
| 缺失 frontmatter | 3 | 34-meta-swarm-guide.md, 35-glossary.md |
| 内容重复 | 1 | quick-start.md ↔ README.md |
| 内容错误 | 1 | 31-holo-swarm-manual.md (命令过时) |

**建议**: 添加 frontmatter 到缺失文件

---

### 4. docs/40-operations/ (12 文件)

**状态**: ✅ 已修复断链

| 问题类型 | 数量 | 文件 |
|----------|------|------|
| 断链 | 7 | archive/ 目录中的旧链接 |
| 重复内容 | 2 | 部署指南 3 个版本 |

**建议**: 合并重复的 runbook

---

### 5. docs/50-reference/ (24 文件)

**状态**: ⚠️ 需修复

| 问题类型 | 数量 | 文件 |
|----------|------|------|
| 断链 | 10+ | 多个文件 |
| 缺失 frontmatter | 5 | 60-testing-guide.md 等 |
| 内容重叠 | 2 | performance ↔ benchmark |

**建议**: 合并性能文档

---

### 6. docs/60-api/ (11 文件)

**状态**: ✅ 良好

| 问题类型 | 数量 | 文件 |
|----------|------|------|
| 断链 | 1 | 测试文件路径 |
| frontmatter | 1 | 60-openapi-guide.md 格式不同 |

---

## 🔴 高优先级修复项

### 必须修复

1. **断链修复**
   - docs/00-overview/01-product-overview.md:244 → `./00-文档导航.md`
   - docs/00-overview/02-quick-start.md:237-240 → API/DEVELOPER/CLI GUIDE
   - docs/20-architecture/20-system-architecture.md:436-439 → 中文文件名

2. **Frontmatter 补全**
   - docs/30-user-guides/34-meta-swarm-guide.md
   - docs/30-user-guides/35-glossary.md
   - docs/50-reference/60-80 系列

3. **重复内容合并**
   - 00-overview: 05-agents.md → 03-contributing.md
   - 50-reference: 61 + 80 → 单一性能指南

---

## 📝 修复进度

| 目录 | 状态 | 说明 |
|------|------|------|
| 40-operations | ✅ 完成 | 已修复断链，添加重定向 |
| 60-api | ✅ 良好 | 仅 1 个小问题 |
| 00-overview | ✅ 完成 | 修复 6 个断链 |
| 20-architecture | ✅ 完成 | 修复 4 个中文链接 |
| 30-user-guides | ✅ 完成 | 文件有 frontmatter (审查结果有误) |
| 50-reference | ✅ 完成 | 修复 SLO/API/Architecture 链接 |
| 60-api | ✅ 完成 | 验证测试文件链接有效 |

---

*报告自动生成 - 2026-03-21*
