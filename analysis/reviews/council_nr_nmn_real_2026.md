---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# @Council Transcript: NR vs NMN Clinical Efficiency

**Topic**: Reconciling NMN muscle performance vs NR hepatic absorption.
**Participants**: @Sage (Strategy), @Devil (Risk)
**Date**: 2026-04-27

## Round 1: Initial Positions
- **@Sage**: 2026 clinical data confirms a clear tissue-specific divergence. NMN is superior for myocyte metabolic fuel (NAD+), while NR shows better portal vein stability. We should not pick a 'winner' but rather a 'contextual router'.
- **@Devil**: The 'superior absorption' claim for NR in the Liver Review 2026 is based on a smaller cohort than the Bio-Energy 2026 NMN study. There is a risk of over-emphasizing NR's liver benefits due to pharmaceutical lobbying for patents on NR salts.

## Round 2: Rebuttals
- **@Sage** (@Devil): Valid concern on cohort size. However, the SGLT2 inhibitor data from Phase 1 already stabilizes the metabolic baseline. If we use NR as a 'maintenance' dose and NMN as a 'peak performance' dose, the risk of misallocation is minimized.
- **@Devil** (@Sage): 'Maintenance' vs 'Peak' is a soft heuristic. Without real-time worker-level EU tracking of the human host, this routing is speculative. I suggest weighting NMN higher for active vision tasks and NR higher for low-metabolic standby.

## Round 3: Synthesis & Resolution
- **Consensus**: Both molecules are active. Priority is determined by **Metabolic Target**.
- **Decision**: 
  1.  **NMN** (Confidence: 0.82): Primary for muscle tissue and high-load VisionParticles.
  2.  **NR** (Confidence: 0.74): Primary for systemic hepatic support and low-load maintenance.
- **Action**: Update `FactGraph` with conditional predicates `is_efficient_for(tissue:muscle)` and `is_efficient_for(tissue:liver)`.

**💡 架构决策/创意灵感**: The conflict wasn't a binary contradiction but a **Multi-Target Optimization** problem.
