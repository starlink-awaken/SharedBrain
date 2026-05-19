---
Type: Tutorial
Status: ACTIVE
Decision: architecture-semantic-layer-contract-v1
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-15'
Authority: docs/AGENTS.md
Layer: L1
Summary: Hybrid-audience journey router for choosing the right SharedBrain user path by goal, stage, and role.
Tags:
  - tutorial
  - routing
  - user-journeys
  - user-stories
  - onboarding
---

## 0. 形式化摘要 ≝

- Goal: help readers choose the right SharedBrain documentation path for their current goal.
- Scope: journey-stage routing, audience fit, representative user stories, and canonical document mapping.
- Success condition: a reader can identify the next canonical document without relying on duplicated setup or command walkthroughs.

## 🤖 AI Semantic Context

> **AI guidance**: use this page when a user asks "where should I start?", "which doc should I read next?", or "which path fits my role?"
>
> **Use this page to choose the right path for your goal** across onboarding, daily work, governance, and extension scenarios.
>
> **This page intentionally avoids step-by-step command walkthroughs** so that root bootstrap belongs in [../../../QUICKSTART.md](../../../QUICKSTART.md), first-task execution belongs in [../01-getting-started/03-first-task.md](../01-getting-started/03-first-task.md), and broader operational detail stays in [../03-guides/comprehensive-user-guide.md](../03-guides/comprehensive-user-guide.md).

# User Journeys and Stories

This tutorial-style router is for readers who know what outcome they want, but not yet which SharedBrain document is the right next stop.

## Who this guide is for

- **new user**: you want a safe starting point and a first successful outcome.
- **developer/builder**: you want to move from first success into regular task, CLI, and extension-facing work.
- **platform/operator**: you want the canonical run/observe/recover path without reading every guide end to end.
- **governance owner**: you want to understand approval, release-truth, and scale-oriented routing.
- **ecosystem extender**: you want to evaluate packaging, compatibility, and ecosystem growth paths before expanding SharedBrain.

## How to use this router

1. Match your current goal to the closest journey stage.
2. Confirm the audience row that best fits your role.
3. Open the linked canonical doc instead of searching across overlapping guides.
4. Stop when you reach the documented success outcome, then follow the listed next step.

## Prerequisites

- You have access to the repository and can browse the docs tree.
- If you have not installed or bootstrapped SharedBrain yet, start with [../../../QUICKSTART.md](../../../QUICKSTART.md) and [../01-getting-started/01-installation.md](../01-getting-started/01-installation.md).
- If you need the first executable workflow rather than routing help, jump straight to [../01-getting-started/03-first-task.md](../01-getting-started/03-first-task.md).
- If you already work in SharedBrain daily and want a broad handbook, use [../03-guides/comprehensive-user-guide.md](../03-guides/comprehensive-user-guide.md).

## Journey stages

| Stage | Best for | Canonical docs | Success outcome | Next step |
|---|---|---|---|---|
| Discover | Readers deciding whether SharedBrain fits their problem space | [../../../QUICKSTART.md](../../../QUICKSTART.md), [../03-guides/canonical-routing-table.md](../03-guides/canonical-routing-table.md) | You know the canonical entrypoints and where onboarding truth lives | Move to **Install** if you are ready to set up, or to **Daily Use** if you already run SharedBrain |
| Install | Readers preparing a working environment | [../01-getting-started/01-installation.md](../01-getting-started/01-installation.md), [../../../QUICKSTART.md](../../../QUICKSTART.md) | You know the supported setup path and prerequisite expectations | Move to **First Success** |
| First Success | Readers who want one validated starting workflow | [../01-getting-started/03-first-task.md](../01-getting-started/03-first-task.md), [../02-user-manual/user-manual.md](../02-user-manual/user-manual.md) | You understand what "first success" means and which tutorial owns it | Move to **Daily Use** |
| Daily Use | Readers who need practical command surfaces, habits, and recurring flows | [../03-guides/cli-guide.md](../03-guides/cli-guide.md), [../03-guides/comprehensive-user-guide.md](../03-guides/comprehensive-user-guide.md), [../../03-operations/runbook.md](../../03-operations/runbook.md) | You know where to go for everyday usage, operator recovery, and practical reference | Move to **Governance/Scale** or **Ecosystem Expansion** as your scope grows |
| Governance/Scale | Readers who own approvals, release truth, or multi-team rollout choices | [../../04-releases/README.md](../../04-releases/README.md), [../03-guides/role-ecosystem-packaging.md](../03-guides/role-ecosystem-packaging.md), [../../03-operations/runbook.md](../../03-operations/runbook.md) | You know which docs govern release truth, packaging, and operational escalation | Move to **Ecosystem Expansion** when you need packaging or integration growth |
| Ecosystem Expansion | Readers extending SharedBrain through roles, packaging, and ecosystem-facing choices | [../03-guides/role-ecosystem-packaging.md](../03-guides/role-ecosystem-packaging.md), [../03-guides/cli-guide.md](../03-guides/cli-guide.md), [../03-guides/canonical-routing-table.md](../03-guides/canonical-routing-table.md) | You can choose the right packaging and compatibility path before expanding the surface area | Return to the specific guide for the extension or integration you are shipping |

## User types and representative stories

| User type | Representative story | Best starting route | Why this route fits |
|---|---|---|---|
| new user | As a new user, I want a trustworthy starting path, so that I can reach first success without guessing which guide is canonical. | [../../../QUICKSTART.md](../../../QUICKSTART.md) -> [../01-getting-started/01-installation.md](../01-getting-started/01-installation.md) -> [../01-getting-started/03-first-task.md](../01-getting-started/03-first-task.md) | This keeps bootstrap, install, and first-task flow in their canonical homes |
| developer/builder | As a developer/builder, I want to move from my first success into repeatable daily workflows, so that I can submit work and navigate the CLI with confidence. | [../01-getting-started/03-first-task.md](../01-getting-started/03-first-task.md) -> [../03-guides/cli-guide.md](../03-guides/cli-guide.md) -> [../03-guides/comprehensive-user-guide.md](../03-guides/comprehensive-user-guide.md) | This route starts with validated onboarding and then hands off to the practical references |
| platform/operator | As a platform/operator, I want the canonical operating and recovery references, so that I can monitor, stabilize, and recover SharedBrain safely. | [../03-guides/comprehensive-user-guide.md](../03-guides/comprehensive-user-guide.md) -> [../../03-operations/runbook.md](../../03-operations/runbook.md) | This route avoids tutorial noise and sends you to the operator-oriented narrative and runbook |
| governance owner | As a governance owner, I want release-truth and packaging entrypoints, so that I can review growth decisions with clear canonical sources. | [../../04-releases/README.md](../../04-releases/README.md) -> [../03-guides/role-ecosystem-packaging.md](../03-guides/role-ecosystem-packaging.md) -> [../03-guides/canonical-routing-table.md](../03-guides/canonical-routing-table.md) | This route centers policy, release truth, and canonical-vs-compatibility boundaries |
| ecosystem extender | As an ecosystem extender, I want to understand packaging and compatibility paths, so that I can expand SharedBrain without confusing experimental routes with default ones. | [../03-guides/role-ecosystem-packaging.md](../03-guides/role-ecosystem-packaging.md) -> [../03-guides/cli-guide.md](../03-guides/cli-guide.md) -> [../03-guides/canonical-routing-table.md](../03-guides/canonical-routing-table.md) | This route frames expansion as a governed choice rather than a grab bag of commands |

## Goal-based routes

| If your goal is... | Start here | Then continue to | Stop when... |
|---|---|---|---|
| understand where SharedBrain begins | [../../../QUICKSTART.md](../../../QUICKSTART.md) | [../03-guides/canonical-routing-table.md](../03-guides/canonical-routing-table.md) | you know which docs are canonical versus compatibility-only |
| install and prepare a working environment | [../01-getting-started/01-installation.md](../01-getting-started/01-installation.md) | [../01-getting-started/03-first-task.md](../01-getting-started/03-first-task.md) | you are ready for the dedicated first-task walkthrough |
| achieve first success quickly | [../01-getting-started/03-first-task.md](../01-getting-started/03-first-task.md) | [../03-guides/cli-guide.md](../03-guides/cli-guide.md) | you can identify the runtime surfaces you will use next |
| operate SharedBrain every day | [../03-guides/comprehensive-user-guide.md](../03-guides/comprehensive-user-guide.md) | [../../03-operations/runbook.md](../../03-operations/runbook.md) | you know where daily usage ends and operational recovery begins |
| govern rollout, approvals, or release truth | [../../04-releases/README.md](../../04-releases/README.md) | [../03-guides/role-ecosystem-packaging.md](../03-guides/role-ecosystem-packaging.md) | you can point teammates to the right scale and governance sources |
| extend the ecosystem responsibly | [../03-guides/role-ecosystem-packaging.md](../03-guides/role-ecosystem-packaging.md) | [../03-guides/canonical-routing-table.md](../03-guides/canonical-routing-table.md) | you know the packaging path and compatibility boundary before implementation |

## Success outcomes and next steps

- If you are still deciding whether SharedBrain fits your needs, your next step is [../../../QUICKSTART.md](../../../QUICKSTART.md).
- If you are setting up a working environment, your next step is [../01-getting-started/01-installation.md](../01-getting-started/01-installation.md).
- If you need a first verified workflow, your next step is [../01-getting-started/03-first-task.md](../01-getting-started/03-first-task.md).
- If you are transitioning into recurring usage, your next step is [../03-guides/cli-guide.md](../03-guides/cli-guide.md) or [../03-guides/comprehensive-user-guide.md](../03-guides/comprehensive-user-guide.md).
- If you are responsible for recovery, operations, or service continuity, your next step is [../../03-operations/runbook.md](../../03-operations/runbook.md).
- If you are scaling packaging, policy, or release governance, your next step is [../../04-releases/README.md](../../04-releases/README.md) and [../03-guides/role-ecosystem-packaging.md](../03-guides/role-ecosystem-packaging.md).
