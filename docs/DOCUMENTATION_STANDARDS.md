---
Type: Standard
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-21'
Authority: docs/AGENTS.md
Layer: L0
Summary: Documentation standards, templates, and guidelines for SharedBrain B-OS documentation contributors.
Tags:
  - standards
  - documentation
  - guidelines
  - templates
---

# Documentation Standards

> **For**: All documentation contributors  
> **Purpose**: Ensure consistent, high-quality documentation

---

## Document Structure

### Required YAML Frontmatter

Every document must start with:

```yaml
---
Type: <Type>
Status: ACTIVE | DEPRECATED | DRAFT
Version: M.m.p
Owner: '@GitHubHandle'
Updated: 'YYYY-MM-DD'
Authority: <parent-doc-path>
Layer: L0-L7
Summary: One-line description (max 150 chars)
Tags:
  - tag1
  - tag2
---
```

### Type Definitions

| Type | Use For | Example |
|------|---------|---------|
| `Guide` | Step-by-step instructions | Installation guide |
| `Tutorial` | Hands-on learning | First task tutorial |
| `Reference` | Command/API docs | CLI reference |
| `Concept` | Explanations | Architecture concepts |
| `Index` | Navigation pages | Section README |
| `Standard` | Rules/guidelines | This document |
| `ADR` | Architecture decisions | ADR-001 |
| `Report` | Analysis/audit reports | Security audit |

### Status Definitions

- **ACTIVE**: Current, maintained, accurate
- **DEPRECATED**: Will be removed, use alternative
- **DRAFT**: Work in progress, not final

---

## Document Template

### Guide Template

```markdown
---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: 'YYYY-MM-DD'
Authority: docs/AGENTS.md
Layer: L1
Summary: Brief description
Tags:
  - guide
  - topic
---

## 0. 形式化摘要 ≝

```logic
Document(Title) :
    Define(Goal)    : What this doc achieves
    Define(Scope)   : What's covered
□ (Success_Condition ↔ Measurable_outcome)
Constraint: "[!!] Important constraint"
```

## 🤖 AI Semantic Context

> **AI 指引**: When to use this doc
>
> **使用时机**:
> 1. When to use this
> 2. Another use case
>
> **禁止行为**:
> - Don't do X
> - Don't do Y

---

# Document Title

> **Time Required**: X minutes  
> **Difficulty**: Beginner/Intermediate/Advanced

## Prerequisites

- Item 1
- Item 2

## Step 1: Title

Instructions...

```bash
# Code example
command --flag value
```

### Explanation

Why this step matters...

## Step 2: Title

...

---

## Troubleshooting

### "Error message"

**Problem**: Description

**Solution**:
```bash
# Fix commands
```

---

## Next Steps

- [Link to next doc](path.md)
- [Another resource](path.md)

---

*Last Updated: YYYY-MM-DD*
```

---

## Writing Guidelines

### Language

- **English**: Primary language for all docs
- **Chinese**: Allowed in specific sections (formal summaries)
- **Consistency**: Don't mix languages in same paragraph

### Tone

- **Professional**: Clear, concise, accurate
- **Friendly**: Approachable, helpful
- **Consistent**: Same terms throughout

### Formatting

#### Headers

```markdown
# H1 - Document title only
## H2 - Main sections
### H3 - Subsections
#### H4 - Details (avoid if possible)
```

#### Code Blocks

- Use fenced blocks with language
- Include comments for complex code
- Show expected output when helpful

```markdown
```bash
# Good: Has language tag
echo "Hello"
```

```
# Bad: No language tag
echo "Hello"
```
```

#### Tables

Use for:
- Comparisons
- Option references
- Status summaries

```markdown
| Column 1 | Column 2 | Column 3 |
|----------|----------|----------|
| Data 1   | Data 2   | Data 3   |
```

#### Lists

- Use `-` for unordered lists
- Use `1.` for ordered lists
- Use checkboxes `- [ ]` for tasks

### Special Sections

#### Formal Summary (形式化摘要)

Required at the beginning after YAML:

```markdown
## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : What it does
    Define(Scope)   : What's included
□ (Success ↔ Measurable_result)
Constraint: "[!!] Important rule"
```
```

#### AI Semantic Context

Required for AI guidance:

```markdown
## 🤖 AI Semantic Context

> **AI 指引**: Brief instruction
>
> **使用时机**:
> 1. When to use
> 2. Another case
>
> **禁止行为**:
> - Don't do X
```

#### Troubleshooting

Always include if document has steps:

```markdown
## Troubleshooting

### "Error message"

**Problem**: Description

**Solution**: Steps to fix
```

---

## Link Standards

### Internal Links

Use relative paths:

```markdown
# Good
[Installation](../01-getting-started/01-installation.md)
[CLI Guide](../03-guides/cli-guide.md)

# Bad
[Installation](https://github.com/.../01-installation.md)
```

### Cross-References

Reference related documents:

```markdown
---

## Related Documents

- [Installation](path.md) - Prerequisite
- [Architecture](path.md) - Deep dive
- [CLI Reference](path.md) - Command details
```

---

## Visual Elements

### Mermaid Diagrams

Use for:
- Architecture diagrams
- Flowcharts
- Sequence diagrams

```markdown
```mermaid
flowchart TB
    A[Start] --> B{Decision}
    B -->|Yes| C[Action 1]
    B -->|No| D[Action 2]
```
```

### Images

Store in `docs/_assets/images/`:

```markdown
![Alt text](../_assets/images/diagram.png)
```

Image requirements:
- PNG or SVG format
- Max width: 1200px
- Descriptive filename
- Include alt text

---

## Review Checklist

Before submitting documentation:

### Content

- [ ] Goal is clear
- [ ] Steps are complete
- [ ] Examples are tested
- [ ] Troubleshooting covers common issues

### Format

- [ ] YAML frontmatter present
- [ ] Formal summary included
- [ ] AI context included
- [ ] Headers use correct levels
- [ ] Code blocks have language tags

### Quality

- [ ] No spelling errors
- [ ] No broken links
- [ ] Consistent terminology
- [ ] Updated date is current

### Metadata

- [ ] Type is appropriate
- [ ] Status is correct
- [ ] Owner is set
- [ ] Tags are relevant

---

## File Organization

### Directory Structure

```
docs/
├── README.md                 # Documentation index
├── DOCUMENTATION_STANDARDS.md # This file
├── 01-users/                 # User docs
│   ├── README.md
│   ├── 01-getting-started/
│   ├── 02-core-concepts/
│   ├── 03-docs/archive/root_cleanup_20260428/tutorials/
│   └── 04-faq/
├── 02-developers/            # Developer docs
├── 03-operations/            # Operations docs
├── 04-releases/              # Release docs
├── 05-agents/                # Agent guides
├── 99-internal/              # Internal docs
│   ├── 01-reports/
│   ├── 02-plans/
│   ├── 03-adrs/
│   ├── 04-archive/
│   └── 05-wip/
└── _assets/                  # Shared assets
    ├── images/
    ├── diagrams/
    └── templates/
```

### Naming Conventions

- Use lowercase with hyphens: `file-name.md`
- README.md for directory indices
- Number prefixes for ordering: `01-`, `02-`
- Descriptive names: `installation.md` not `inst.md`

---

## Maintenance

### Regular Updates

Review and update documents:

| Frequency | Action |
|-----------|--------|
| Monthly | Check for broken links |
| Quarterly | Review outdated content |
| Per Release | Update version references |
| On Demand | Fix reported issues |

### Deprecation Process

1. Update Status to `DEPRECATED`
2. Add deprecation notice at top
3. Link to replacement document
4. Remove from navigation after 3 months

---

## Tools

### Recommended

- **Editor**: VS Code with Markdown extensions
- **Linting**: markdownlint
- **Links**: lychee (link checker)
- **Spell**: cspell
- **Diagrams**: Mermaid Live Editor

### VS Code Extensions

```json
{
  "recommendations": [
    "yzhang.markdown-all-in-one",
    "davidanson.vscode-markdownlint",
    "streetsidesoftware.code-spell-checker",
    "bierner.markdown-mermaid"
  ]
}
```

---

## Examples

### Good Example

See [Installation Guide](01-users/01-getting-started/01-installation.md) for a complete example.

### Bad Example

```markdown
# Installation

Just run these commands:

pip install -r requirements.txt
bos daemon start

Done!
```

**Problems**:
- No YAML frontmatter
- No prerequisites
- Untested commands
- No troubleshooting
- No links

---

## Questions?

- 📖 See [example documents](01-users/01-getting-started/)
- 💬 Ask in [GitHub Discussions](https://github.com/starlink-awaken/SharedBrain/discussions)
- 📝 Check [existing docs](../) for patterns

---

*Last Updated: 2026-03-21*  
*Version: 1.0.0*
