# Specification - RFC-015: Nectar Reward Loop & Utility Engine

## Overview
RFC-015 activates the automated economic metabolism of SharedBrain. It implements a closed-loop reward system where Agents earn EU based on multi-dimensional utility, supported by inflation control, gene royalties, and humane hibernation protocols.

## Functional Requirements
- **Multi-Trigger Automated Minting**:
    - Trigger Mint events on `Task Completion`, `Incremental Feedback Acceptance`, and `Audit-Verified Milestones`.
- **Comprehensive Inflation Control**:
    - Implement a dynamic inflation coefficient ($I_c$) based on both total EU supply and the velocity of money (transaction volume/time).
    - Automatically scale the `utility_reward_multiplier` based on $I_c$ to maintain economic stability.
- **Dynamic Gene-Royalty System**:
    - Reward GENE creators with a share of Nectar rewards when their fragments are reused by other Agents.
    - Implement a `Dynamic-Decay` model: as a fragment becomes a "standard" (high usage), its royalty percentage decreases, transitioning it into a public good.
- **Hibernation & Dreaming Mode**:
    - Implement "Dreaming Mode" for low-balance Agents.
    - During hibernation, Agents perform `Self-Maintenance` (cleanup) and `Memory-Consolidation` (Synapse syncing) while receiving minimal welfare grants.

## Non-Functional Requirements
- **Performance**: High-frequency transactions must use `Memory-Sync-Ledger` caching before periodic persistence.
- **Security**: Mandatory `Safety-Penalty` in the scoring engine; any execution triggering security warnings incurs a 50% reward reduction.
- **Transparency**: Every Mint/Slash event must be traceable via `TraceID` on the Event Bus.

## Acceptance Criteria
- [ ] An Agent successfully receives incremental rewards for a multi-step task.
- [ ] The inflation coefficient increases and reduces rewards when system-wide transaction volume spikes.
- [ ] A GENE creator receives a royalty dividend when another Agent uses their logic fragment.
- [ ] A low-EU Agent enters Dreaming Mode and successfully executes memory consolidation tasks.
