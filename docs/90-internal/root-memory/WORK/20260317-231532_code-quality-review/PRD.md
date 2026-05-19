---
task: Code quality review of HarvestOrchestrator production enhancements
slug: 20260317-231532_code-quality-review
effort: extended
phase: observe
progress: 0/18
mode: interactive
started: 2026-03-17T23:15:32+00:00
updated: 2026-03-17T23:15:32+00:00
Authority: docs/AGENTS.md
---

## Context

Comprehensive code quality review of production enhancements to the HarvestOrchestrator class in the D-Harvest organ. The changes add 5 new utility modules (retry, rate limiting, deduplication, error classification, versioning) with dependency injection pattern. Review requested to identify: parameter sprawl, import patterns, error handling, dependency injection issues, documentation quality, type safety, and placeholder code problems.

### Risks

- **Parameter explosion** may make API difficult to use and maintain
- **Premature instantiation** of utility objects wastes resources
- **Circular import risk** from runtime imports in __init__
- **Placeholder code** (items_count=1) could mislead calling code
- **String conversion** of None content produces "None" string
- **Broad exception handling** may mask unexpected failures
- **External reference codes** (ISC-12, etc.) lack context

## Criteria

### Parameter Sprawl & API Design
- [ ] ISC-1: __init__ has 9 parameters which exceeds recommended 7 parameter maximum
- [ ] ISC-2: No configuration dataclass pattern used despite existing codebase patterns (HarnessConfig, D-Memory config)
- [ ] ISC-3: All 5 enhancement parameters use same Optional['Type'] = None pattern
- [ ] ISC-4: No builder pattern or factory method for complex initialization scenarios
- [ ] ISC-5: Client code must know all 5 utility types to instantiate correctly

### Import & Module Structure
- [ ] ISC-6: Runtime imports inside __init__ after TYPE_CHECKING imports may cause circular dependencies
- [ ] ISC-7: TYPE_CHECKING imports duplicate runtime import list (DRY violation)
- [ ] ISC-8: utils/__init__.py imports from modules that may not exist yet (versioning path error)
- [ ] ISC-9: Import statements repeated twice (TYPE_CHECKING + runtime) for same modules

### Dependency Injection & Instantiation
- [ ] ISC-10: `param or Default()` pattern instantiates all 5 utilities even when unused
- [ ] ISC-11: No lazy initialization pattern for expensive utilities (deduplication loads disk cache)
- [ ] ISC-12: RetryExecutor creates RetryPolicy() even when retry_executor provided
- [ ] ISC-13: ContentDeduplicator creates cache_dir and loads disk cache immediately

### Error Handling & Type Safety
- [ ] ISC-14: harvest_cycle catches bare Exception on line 149 instead of specific exception types
- [ ] ISC-15: str(harvested.get("content", "")) converts None to "None" string literal
- [ ] ISC-16: No validation that harvested dict contains required "content" key
- [ ] ISC-17: items_count=1 placeholder may mislead callers about actual harvest count

### Documentation & Maintainability
- [ ] ISC-18: Comments reference external codes (ISC-12, ISC-11) without explanation
