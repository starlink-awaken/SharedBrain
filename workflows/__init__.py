# ---
# domain: workflows
# layer: tool
# status: active
# ---
"""Workflows — composable knowledge pipeline steps and scenarios.

Scenarios (user-facing named workflows):
    standard         ingest → council → analyze
    quick-analysis   analyze only
    full-review      ingest → council → analyze → perceive → reflect → evolve
    learning-cycle   analyze → reflect → evolve
    knowledge-refresh ingest → perceive → analyze

Steps (individual pipeline capabilities):
    ingest      Knowledge ingestion from personal data sources
    council     Conflict detection + Council deliberation + weighted merge
    analyze     Task decomposition + multi-source retrieval + insight generation
    perceive    External web search + scraping + FactGraph injection
    reflect     Retrospective recording + lesson extraction + pattern detection
    evolve      ROI evaluation + pattern distillation + genome commitment
"""
