# P2 Review Tasks Closure Bugfix Design

## Overview

Three P2 priority tasks (Sprint 0 Calibration, V5 Post-MVP Hardening, Agentic Workflow Phase 1) have completed implementation with all tests passing, but lack final closure work. The bug manifests as a status inconsistency: all individual task items are marked complete ([x]) with ✅ timestamps, but section headers still display ⚠️ (review needed) instead of ✅ (completed). Additionally, plan files contain unchecked Definition of Done checkboxes, and documentation synchronization between `05-actors/04-tasks/global-todo.md` and `06-context/20-projects/todos/global-todo.md` is incomplete.

This fix will implement a systematic verification and status update process to accurately reflect completed work, ensuring project state consistency and traceability.

## Glossary

- **Bug_Condition (C)**: The condition where all task items are complete but section status remains ⚠️ instead of ✅
- **Property (P)**: The desired behavior where completed tasks have ✅ status and all checkboxes are updated
- **Preservation**: Existing task tracking, timestamp formats, and incomplete task statuses must remain unchanged
- **Plan Files**: Markdown files in `.sisyphus/plans/` containing task execution details and Definition of Done checklists
- **Global Todo**: Two synchronized files tracking project-wide task status (`05-actors/04-tasks/global-todo.md` and `06-context/20-projects/todos/global-todo.md`)
- **Status Markers**: ⚠️ (review needed), ✅ (completed), ⏳ (in progress)

## Bug Details

### Fault Condition

The bug manifests when all individual task items within a P2 review section are marked complete ([x]) with ✅ timestamps, but the section header status marker remains ⚠️ (review needed). The system is not automatically updating section-level status based on task completion, nor updating the corresponding plan file checkboxes.

**Formal Specification:**
```
FUNCTION isBugCondition(section)
  INPUT: section of type TaskSection
  OUTPUT: boolean
  
  RETURN section.allTaskItemsComplete == true
         AND section.allTestsPassing == true
         AND section.headerStatus == "⚠️"
         AND section.planFileCheckboxesIncomplete == true
         AND section.documentationNotSynced == true
END FUNCTION
```

### Examples

- **Sprint 0 Calibration**: All 3 task items marked [x] with ✅ 2026-02-27, 75/75 tests pass, but header shows "Sprint 0 Calibration - Partial Complete ⚠️" instead of "Sprint 0 Calibration - Complete ✅"

- **V5 Post-MVP Hardening**: All 4 task items marked [x] with ✅ 2026-02-27, all tests pass (HiveMemory: 46 tests, ZK-PoA: 18 tests, ResidualExtractor: 2 tests), but header shows "V5 Post-MVP Hardening - Review Needed ⚠️" instead of "V5 Post-MVP Hardening - Complete ✅"

- **Agentic Workflow Phase 1**: All 4 task items marked [x] with ✅ 2026-02-27, ReActLoop 22 tests pass, but header shows "Agentic Workflow Phase 1 - Review Needed ⚠️" instead of "Agentic Workflow Phase 1 - Complete ✅"

- **Plan File Issue**: `.sisyphus/plans/sprint-0-calibration-execution.md` has "Definition of Done" section with unchecked boxes despite all TODOs being [x]

## Expected Behavior

### Preservation Requirements

**Unchanged Behaviors:**
- Tasks still in progress (with incomplete items) must continue to display ⚠️ or ⏳ status markers
- All historical timestamps and completion dates must remain unchanged
- Task items that are not complete must remain unchecked
- File structure, formatting, and metadata in plan files must be preserved
- Other unrelated tasks in global-todo.md files must remain unaffected

**Scope:**
All sections that do NOT have all task items complete should be completely unaffected by this fix. This includes:
- Sections with mixed [x] and [ ] checkboxes
- Sections explicitly marked as in-progress or draft
- Any RFC or TODO items not related to the three P2 tasks
- Test coverage metrics and quality indicators in verification reports

## Hypothesized Root Cause

Based on the bug description, the most likely issues are:

1. **Manual Status Update Process**: The system relies on manual updates to section headers, and the person completing the tasks updated individual items but forgot to update the section-level status marker from ⚠️ to ✅.

2. **Plan File Disconnect**: The Definition of Done checkboxes in plan files (`.sisyphus/plans/*.md`) are not automatically synchronized with the TODO completion status, requiring separate manual updates that were not performed.

3. **Documentation Synchronization Gap**: The two global-todo.md files (`05-actors/04-tasks/` and `06-context/20-projects/todos/`) are manually synchronized, and the update process was incomplete or only applied to one file.

4. **Missing Verification Report Generation**: There is no automated process to generate final verification reports when all tasks in a plan complete, so these reports were never created.

## Correctness Properties

Property 1: Fault Condition - Status Markers Reflect Completion

_For any_ task section where all individual task items are marked complete ([x]), all tests pass, and all implementation is verified, the fixed system SHALL update the section header status from ⚠️ to ✅, update all corresponding plan file checkboxes to [x], and generate a final verification report documenting the completion.

**Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5, 2.6**

Property 2: Preservation - Incomplete Task Status

_For any_ task section where NOT all task items are complete (contains [ ] checkboxes or is explicitly marked as in-progress), the fixed system SHALL produce exactly the same status markers and documentation state as before, preserving all existing ⚠️, ⏳, or other status indicators for incomplete work.

**Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**

## Fix Implementation

### Changes Required

Assuming our root cause analysis is correct:

**File**: `06-context/20-projects/todos/global-todo.md`

**Function**: Manual status update (lines 79, 85, 92)

**Specific Changes**:
1. **Sprint 0 Calibration Header**: Change from "Sprint 0 Calibration - Partial Complete ⚠️" to "Sprint 0 Calibration - Complete ✅ 2026-02-27"

2. **V5 Post-MVP Hardening Header**: Change from "V5 Post-MVP Hardening - Review Needed ⚠️" to "V5 Post-MVP Hardening - Complete ✅ 2026-02-27"

3. **Agentic Workflow Phase 1 Header**: Change from "Agentic Workflow Phase 1 - Review Needed ⚠️" to "Agentic Workflow Phase 1 - Complete ✅ 2026-02-27"

**File**: `05-actors/04-tasks/global-todo.md`

**Function**: Synchronize status updates from project-level global-todo

**Specific Changes**:
4. **Mirror Status Updates**: Apply the same three header status changes as in `06-context/20-projects/todos/global-todo.md` to maintain consistency

**File**: `.sisyphus/plans/sprint-0-calibration-execution.md`

**Function**: Update Definition of Done checkboxes (lines in "Definition of Done" section)

**Specific Changes**:
5. **Check All DoD Boxes**: Update all [ ] checkboxes in the "Definition of Done" section to [x] since all 75/75 tests pass and all acceptance criteria are met

**File**: `.sisyphus/plans/v5-post-mvp-hardening.md`

**Function**: Update Implementation Steps checkboxes

**Specific Changes**:
6. **Check All Implementation Steps**: Update all [ ] checkboxes in the "Implementation Steps" section to [x] since HiveMemory, ZK-PoA, and ResidualExtractor are all implemented and tested

**File**: `.sisyphus/plans/agentic-workflow-phase1.md`

**Function**: Update TODOs section checkboxes

**Specific Changes**:
7. **Check All TODO Items**: Update all [ ] checkboxes in the "TODOs" section to [x] since ReActLoop is fully implemented with 22 passing tests

**New File**: `.sisyphus/evidence/p2-review-tasks-closure-verification-report.md`

**Function**: Generate final verification report

**Specific Changes**:
8. **Create Verification Report**: Generate a comprehensive report documenting:
   - Sprint 0 Calibration: 75/75 tests pass, SOFT_MODE implementation verified
   - V5 Post-MVP Hardening: HiveMemory (46 tests), ZK-PoA (18 tests), ResidualExtractor (2 tests) all passing
   - Agentic Workflow Phase 1: ReActLoop (22 tests) passing with documented LLM integration points
   - Timestamp: 2026-02-27
   - Status: All P2 review tasks complete

## Testing Strategy

### Validation Approach

The testing strategy follows a two-phase approach: first, verify the current buggy state by confirming status inconsistencies exist, then verify the fix correctly updates all status markers and maintains preservation requirements.

### Exploratory Fault Condition Checking

**Goal**: Surface counterexamples that demonstrate the bug BEFORE implementing the fix. Confirm that completed tasks still show ⚠️ status despite all items being [x].

**Test Plan**: Write verification scripts that parse the markdown files and assert that sections with all [x] items have ⚠️ headers. Run these checks on the UNFIXED files to observe the inconsistency and understand the scope.

**Test Cases**:
1. **Sprint 0 Status Check**: Parse `06-context/20-projects/todos/global-todo.md` line 79, assert header contains "⚠️" while all child items are [x] (will fail on unfixed code - demonstrates bug)
2. **V5 Post-MVP Status Check**: Parse line 85, assert header contains "⚠️" while all child items are [x] (will fail on unfixed code - demonstrates bug)
3. **Agentic Workflow Status Check**: Parse line 92, assert header contains "⚠️" while all child items are [x] (will fail on unfixed code - demonstrates bug)
4. **Plan File DoD Check**: Parse `.sisyphus/plans/sprint-0-calibration-execution.md` Definition of Done section, assert checkboxes are [ ] while TODOs are [x] (will fail on unfixed code - demonstrates bug)

**Expected Counterexamples**:
- Section headers show ⚠️ despite 100% task completion
- Possible causes: manual update process incomplete, no automated status synchronization, missing verification report generation

### Fix Checking

**Goal**: Verify that for all task sections where the bug condition holds (all items complete but status is ⚠️), the fixed files produce the expected ✅ status.

**Pseudocode:**
```
FOR ALL section WHERE isBugCondition(section) DO
  result := applyStatusUpdate(section)
  ASSERT result.headerStatus == "✅"
  ASSERT result.planFileCheckboxes == all_checked
  ASSERT result.verificationReportExists == true
END FOR
```

### Preservation Checking

**Goal**: Verify that for all task sections where the bug condition does NOT hold (incomplete tasks, in-progress work), the fixed files produce the same status markers as the original files.

**Pseudocode:**
```
FOR ALL section WHERE NOT isBugCondition(section) DO
  ASSERT originalFile(section).status == fixedFile(section).status
  ASSERT originalFile(section).timestamps == fixedFile(section).timestamps
  ASSERT originalFile(section).checkboxes == fixedFile(section).checkboxes
END FOR
```

**Testing Approach**: Property-based testing is recommended for preservation checking because:
- It generates many test cases automatically across different task sections
- It catches edge cases where unrelated tasks might be accidentally modified
- It provides strong guarantees that status markers are unchanged for all non-buggy sections

**Test Plan**: Observe behavior on UNFIXED files first for incomplete tasks and in-progress sections, then write property-based tests capturing that their status markers remain unchanged after the fix.

**Test Cases**:
1. **Incomplete Task Preservation**: Observe that RFC tasks with ⏳ status in unfixed files remain ⏳ after fix
2. **Timestamp Preservation**: Observe that all existing ✅ 2026-02-27 timestamps remain unchanged after fix
3. **Unrelated Section Preservation**: Observe that "LLM Integration ✅ COMPLETED 2026-02-27" section remains unchanged after fix
4. **Format Preservation**: Observe that markdown formatting, indentation, and metadata in plan files remain unchanged after fix

### Unit Tests

- Test markdown parsing to identify section headers and their status markers
- Test checkbox counting logic to determine if all items in a section are complete
- Test status marker replacement logic (⚠️ → ✅)
- Test timestamp preservation logic

### Property-Based Tests

- Generate random task sections with varying completion states and verify only 100% complete sections get ✅ status
- Generate random markdown files with mixed complete/incomplete sections and verify preservation of incomplete section statuses
- Test that all timestamps remain unchanged across many scenarios

### Integration Tests

- Test full workflow: parse files → identify complete sections → update status → verify synchronization
- Test that both global-todo.md files remain synchronized after updates
- Test that verification report generation includes all required information
