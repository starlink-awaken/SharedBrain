---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-16'
Authority: docs/AGENTS.md
Layer: L3
Summary: Design spec for a comprehensive SharedBrain whitepaper delivered as a single PDF with a layered main body and appendices.
Tags:
  - whitepaper
  - product
  - architecture
  - pdf
  - design
---

## 0. 形式化摘要 ≝

```logic
Document(SharedBrainWhitepaperDesign) :
    Define(Goal)    : 将现有分散的 SharedBrain 文档整合为一份可交付的综合白皮书
    Define(Scope)   : 愿景、业务、技术、用户、运维、运营、接口、FAQ、案例与附录整合
□ (Whitepaper_Useful ↔ Reader_can_understand_value_architecture_operations_and_adoption_from_one_pdf)
Constraint: "[!!] The whitepaper must integrate canonical docs without creating a competing SSOT for fast-changing implementation detail."
```

## 🤖 AI Semantic Context

> **AI 指引**: 当需要编制对外/对内都可阅读的项目级白皮书、综合说明书或高密度 PDF 资料包时使用本页。
>
> **使用时机**:
> 1. 需要把分散的产品、架构、用户、运维资料整合成一个可阅读的主文档时
> 2. 需要在“一份 PDF”里兼顾高层叙事与技术附录时
>
> **禁止行为**:
> - 不要把本设计理解成逐字复制所有现有文档
> - 不要把白皮书写成新的实现级 SSOT；实现细节仍回指 canonical docs

# SharedBrain Whitepaper Design

## 1. Problem Framing

SharedBrain 当前资料覆盖极广：愿景、产品、架构、模块、接口、用户指南、运维说明、FAQ、案例、白皮书历史稿、内部研究与发布治理工件均已存在，但分散在 `README.md`、`FEATURES_OVERVIEW.md`、`PRODUCT_ARCHITECTURE.md`、`docs/01-users/`、`docs/02-developers/`、`docs/03-operations/`、`docs/20-architecture/`、`docs/50-reference/` 等多处。

用户当前需求不是再新增一个单点指南，而是要一份**完整、可分享、可导出的综合白皮书 PDF**，从商业叙事到技术架构再到运维与案例形成一份单一交付物。

## 2. Approaches Considered

### Option A — Single PDF, layered structure (**Recommended**)

One PDF with:
- **Main body** for vision, value proposition, scenarios, functional architecture, business flow, system architecture, data/information/deployment architecture, and adoption guidance
- **Appendices** for modules, interfaces, user/help docs, FAQs, and case summaries

**Pros**
- Matches the user's “one complete document” ask
- Keeps narrative readable while still comprehensive
- Suitable for external sharing and internal onboarding

**Cons**
- Requires strong boundary control to avoid becoming an unreadable dump

### Option B — Single flat encyclopedia PDF

Everything expanded at the same level in one long document.

**Pros**
- Maximally exhaustive
- Minimal structural decision-making

**Cons**
- High risk of duplication, weak reading flow, and poor executive usability
- Harder to maintain

### Option C — Multi-volume set

Split into separate product, technical, and operations volumes.

**Pros**
- Cleaner audience targeting
- Easier maintenance per volume

**Cons**
- Conflicts with the request for a single comprehensive document

## 3. Chosen Design

Use **Option A**: a **single Markdown source** rendered to **one PDF** with a layered structure:

1. **Main Whitepaper**
   - Vision / mission / product positioning
   - Value proposition and target audiences
   - Application scenarios and business value
   - Functional architecture and business flows
   - System, data, information, and deployment architecture
   - User, operator, developer, and operations perspectives

2. **Appendices**
   - Technical module catalog
   - Interface and API references
   - User/help/operations doc map
   - Cases, scenarios, and FAQ
   - Canonical source map and terminology

This preserves readability while still satisfying the requirement to integrate “all material.”

## 4. Deliverables

### 4.1 Source Markdown

`docs/50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.md`

### 4.2 PDF Export

`docs/50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.pdf`

### 4.3 Supporting Validation

- A structure/coverage test for required sections
- Export verification that the PDF file is generated

## 5. Whitepaper Structure

### Part I — Executive Narrative
1. Project overview
2. Vision, mission, and strategic goals
3. Product positioning and value proposition
4. Stakeholders and audience views

### Part II — Business & Product
5. Application scenarios
6. Core capabilities and maturity view
7. Functional architecture
8. Business processes and operating loops

### Part III — Architecture
9. System architecture
10. Data architecture
11. Information architecture
12. Deployment architecture

### Part IV — Delivery & Operations
13. Technical modules
14. Interface / API landscape
15. User guidance and help system
16. Operations / governance / security / reliability view
17. Operations and adoption perspectives

### Part V — Evidence & Appendices
18. Example cases and solution patterns
19. FAQ / common questions
20. Canonical source map
21. Glossary / terminology

## 6. Source Mapping

Primary source families:

- **Vision / product / value**
  - `README.md`
  - `PRODUCT_ARCHITECTURE.md`
  - `docs/01-users/02-core-concepts/comprehensive-product-solution.md`
- **Capabilities / scenarios**
  - `FEATURES_OVERVIEW.md`
  - `docs/01-users/02-core-concepts/product-capability-map.md`
  - `docs/01-users/03-tutorials/user-journeys-and-stories.md`
- **User / help / FAQ**
  - `docs/01-users/README.md`
  - `docs/01-users/03-guides/comprehensive-user-guide.md`
  - `docs/01-users/04-faq/faq.md`
- **Developer / interfaces**
  - `docs/02-developers/README.md`
  - `docs/02-developers/03-api/README.md`
  - `docs/50-reference/50-api-reference.md`
- **Operations / deployment**
  - `docs/03-operations/README.md`
  - `docs/03-operations/runbook.md`
  - `docs/04-deploy/quickstart-docker.md`
- **Architecture**
  - `docs/20-architecture/20-system-architecture.md`
  - `docs/20-architecture/30-bos-uri-contract-protocol.md`
  - `docs/20-architecture/38-technical-blueprint.md`

## 7. Boundary Rules

The whitepaper should:
- integrate and summarize canonical knowledge,
- link to deeper references where needed,
- avoid reproducing every command or implementation table in full when a canonical doc already owns it.

The whitepaper should not:
- become the new implementation-level SSOT,
- replace CLI reference or OpenAPI spec ownership,
- overstate experimental surfaces as core runtime guarantees.

## 8. Export Strategy

Use `pandoc` to render the Markdown source to a PDF with:
- title metadata
- table of contents
- numbered sections
- standard page layout suitable for reading and sharing

If PDF export needs a LaTeX engine fallback, keep the Markdown source canonical and treat the PDF as a generated artifact.

## 9. Validation Strategy

Minimum validation:
1. Required whitepaper sections exist in the Markdown source
2. Export command successfully generates the PDF
3. The source references current canonical docs rather than conflicting with them

## 10. Scope Check

This is still a large deliverable, but it is tractable as **one document project** because the output is a single integrated artifact rather than multiple independent product features. The risk is not technical complexity but document sprawl; the layered structure solves that.

---

*Last Updated: 2026-05-16*
