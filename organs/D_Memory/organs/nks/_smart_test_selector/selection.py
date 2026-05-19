from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Selection ≡ Module
# 内涵 ≝ {Selection}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Selection)}
# 功能 ⊢ {Init_Selection, Execute_Selection, Validate_Selection}
# =============================================================================

# ---
# domain: D-Memory
# layer: organ
# status: active
# ---

import time
from collections import deque
from pathlib import Path

from ..graph_store import Entity
from ..impact_analyzer import ImpactReport
from .models import SelectionItem, SelectionReport


class SelectionMixin:
    """Selection strategy helpers."""

    DEFAULT_STRATEGIES: list[str]

    def select_tests(
        self,
        changed_files: list[str],
        strategies: list[str] | None = None,
        max_tests: int | None = None,
        max_duration: float | None = None,
        min_coverage: float = 0.8,
    ) -> SelectionReport:
        """Select relevant tests for code changes."""
        self._constraint_check("select_tests")

        if strategies is None:
            strategies = self.DEFAULT_STRATEGIES

        invalid = set(strategies) - set(self.DEFAULT_STRATEGIES)
        if invalid:
            raise ValueError(f"Invalid strategies: {invalid}. Valid: {self.DEFAULT_STRATEGIES}")

        changed_entities = self._find_entities_from_files(changed_files)
        impact_report = None

        if "risk" in strategies or "transitive" in strategies:
            if changed_entities:
                impact_report = self.impact_analyzer.analyze_impact(
                    [entity.entity_id for entity in changed_entities], "modify"
                )

        all_selections: list[SelectionItem] = []
        selection_breakdown: dict[str, int] = {}

        if "direct" in strategies and changed_entities:
            direct_selections = self._select_by_direct_impact(changed_entities)
            all_selections.extend(direct_selections)
            selection_breakdown["direct"] = len(direct_selections)

        if "transitive" in strategies and changed_entities:
            transitive_selections = self._select_by_transitive_impact(changed_entities)
            all_selections.extend(transitive_selections)
            selection_breakdown["transitive"] = len(transitive_selections)

        if "history" in strategies:
            history_selections = self._select_by_history(changed_files)
            all_selections.extend(history_selections)
            selection_breakdown["history"] = len(history_selections)

        if "risk" in strategies and impact_report:
            risk_selections = self._select_by_risk(impact_report)
            all_selections.extend(risk_selections)
            selection_breakdown["risk"] = len(risk_selections)

        if "time" in strategies:
            time_selections = self._select_by_time(changed_files)
            all_selections.extend(time_selections)
            selection_breakdown["time"] = len(time_selections)

        final_selections = self._rank_and_deduplicate(all_selections, max_tests, max_duration)
        coverage_percentage = self._calculate_coverage(final_selections, changed_entities)

        if coverage_percentage < min_coverage:
            final_selections = self._ensure_coverage(
                final_selections, changed_entities, min_coverage, max_tests, max_duration
            )
            coverage_percentage = self._calculate_coverage(final_selections, changed_entities)

        parallel_groups = self._create_parallel_groups(final_selections)
        all_tests = self.discover_tests()

        report = SelectionReport(
            selected_tests=final_selections,
            total_tests_in_suite=len(all_tests),
            selection_ratio=len(final_selections) / max(len(all_tests), 1),
            estimated_duration=sum(test.estimated_duration for test in final_selections),
            coverage_percentage=coverage_percentage,
            selection_breakdown=selection_breakdown,
            parallel_groups=parallel_groups,
        )

        self._deduct_metabolic_tax(amount=2.0 + len(changed_files) * 0.1)
        return report

    def _find_entities_from_files(self, changed_files: list[str]) -> list[Entity]:
        """Find entities associated with changed files."""
        entities: list[Entity] = []
        seen_ids: set[str] = set()

        for file_path in changed_files:
            candidates = self.store.get_candidate_entities(source_file=file_path)
            for candidate in candidates:
                if candidate.entity_id not in seen_ids:
                    seen_ids.add(candidate.entity_id)
                    entity = self.store.get_entity(candidate.entity_id)
                    if entity:
                        entities.append(entity)

            for entity in self.store.search_entities(limit=10000):
                if entity.entity_id not in seen_ids:
                    for source_file in entity.source_files:
                        if file_path in source_file or source_file in file_path:
                            seen_ids.add(entity.entity_id)
                            entities.append(entity)
                            break

        return entities

    def _select_by_direct_impact(self, changed_entities: list[Entity]) -> list[SelectionItem]:
        """Select tests that directly test changed entities."""
        selections: list[SelectionItem] = []

        for entity in changed_entities:
            for test_file in self.get_test_coverage_for_entity(entity.entity_id):
                selections.append(
                    SelectionItem(
                        test_file=test_file,
                        test_function=None,
                        selection_reason=f"Directly tests {entity.name}",
                        priority=1,
                        estimated_duration=self._estimate_test_duration(test_file),
                        coverage_score=1.0,
                        strategy="direct",
                    )
                )

        return selections

    def _select_by_transitive_impact(
        self, changed_entities: list[Entity], depth: int = 2
    ) -> list[SelectionItem]:
        """Select tests for entities affected by changes."""
        selections: list[SelectionItem] = []
        impacted_entity_ids: set[str] = set()

        for entity in changed_entities:
            visited: set[str] = {entity.entity_id}
            queue: deque[tuple[str, int]] = deque([(entity.entity_id, 0)])

            while queue:
                current_id, current_depth = queue.popleft()
                if current_depth >= depth:
                    continue

                relations = self.store.get_relations_for_entity(current_id, direction="outgoing")
                for relation in relations:
                    target_id = relation.target_id
                    if target_id not in visited:
                        visited.add(target_id)
                        impacted_entity_ids.add(target_id)
                        queue.append((target_id, current_depth + 1))

        for entity_id in impacted_entity_ids:
            entity = self.store.get_entity(entity_id)
            if not entity:
                continue

            for test_file in self.get_test_coverage_for_entity(entity_id):
                selections.append(
                    SelectionItem(
                        test_file=test_file,
                        test_function=None,
                        selection_reason=f"Tests entity affected by changes: {entity.name}",
                        priority=2,
                        estimated_duration=self._estimate_test_duration(test_file),
                        coverage_score=0.7,
                        strategy="transitive",
                    )
                )

        return selections

    def _select_by_history(self, changed_files: list[str]) -> list[SelectionItem]:
        """Select tests that historically failed with similar changes."""
        selections: list[SelectionItem] = []

        with self._get_history_connection() as conn:
            for file_pattern in changed_files:
                file_name = Path(file_pattern).name
                cursor = conn.execute(
                    """
                    SELECT test_file, test_function, COUNT(*) as failure_count,
                           AVG(duration) as avg_duration
                    FROM test_history
                    WHERE passed = 0 AND (
                        changed_files LIKE ? OR
                        changed_files LIKE ?
                    )
                    GROUP BY test_file, test_function
                    ORDER BY failure_count DESC
                    LIMIT 20
                """,
                    (f"%{file_pattern}%", f"%{file_name}%"),
                )

                for row in cursor.fetchall():
                    priority = 1 if row["failure_count"] > 2 else 2
                    selections.append(
                        SelectionItem(
                            test_file=row["test_file"],
                            test_function=row["test_function"],
                            selection_reason=(
                                f"Failed {row['failure_count']} times with similar changes"
                            ),
                            priority=priority,
                            estimated_duration=row["avg_duration"]
                            or self._estimate_test_duration(row["test_file"]),
                            coverage_score=0.8,
                            strategy="history",
                        )
                    )

        return selections

    def _select_by_risk(self, impact_report: ImpactReport) -> list[SelectionItem]:
        """Select additional tests based on risk level."""
        selections: list[SelectionItem] = []
        risk_level = impact_report.risk_score

        if risk_level >= 0.8:
            for entity in impact_report.changed_entities + impact_report.direct_impacts:
                for test_file in self.get_test_coverage_for_entity(entity.entity_id):
                    selections.append(
                        SelectionItem(
                            test_file=test_file,
                            test_function=None,
                            selection_reason=f"Critical risk: {entity.name}",
                            priority=1,
                            estimated_duration=self._estimate_test_duration(test_file),
                            coverage_score=0.9,
                            strategy="risk",
                        )
                    )
        elif risk_level >= 0.5:
            for test in self.discover_tests():
                if "integration" in test.test_file.lower():
                    selections.append(
                        SelectionItem(
                            test_file=test.test_file,
                            test_function=test.test_function,
                            selection_reason="High risk: including integration tests",
                            priority=2,
                            estimated_duration=test.estimated_duration,
                            coverage_score=0.6,
                            strategy="risk",
                        )
                    )

        return selections

    def _select_by_time(self, changed_files: list[str]) -> list[SelectionItem]:
        """Select recently modified tests first."""
        selections: list[SelectionItem] = []
        current_time = time.time()
        sorted_tests = sorted(self.discover_tests(), key=lambda test: test.last_modified, reverse=True)
        recent_count = max(1, len(sorted_tests) // 5)

        for test in sorted_tests[:recent_count]:
            age_days = (current_time - test.last_modified) / (24 * 3600)

            if age_days < 1:
                priority = 3
                reason = "Modified within last day"
            elif age_days < 7:
                priority = 4
                reason = "Modified within last week"
            else:
                continue

            selections.append(
                SelectionItem(
                    test_file=test.test_file,
                    test_function=test.test_function,
                    selection_reason=reason,
                    priority=priority,
                    estimated_duration=test.estimated_duration,
                    coverage_score=0.5,
                    strategy="time",
                )
            )

        return selections

    def _rank_and_deduplicate(
        self,
        selections: list[SelectionItem],
        max_tests: int | None,
        max_duration: float | None,
    ) -> list[SelectionItem]:
        """Rank by priority and remove duplicates."""
        seen: dict[str, SelectionItem] = {}

        for selection in selections:
            key = f"{selection.test_file}::{selection.test_function or ''}"

            if key in seen:
                existing = seen[key]
                if selection.priority < existing.priority:
                    seen[key] = selection
                elif selection.priority == existing.priority:
                    selection.selection_reason = (
                        f"{existing.selection_reason}; {selection.selection_reason}"
                    )
                    selection.coverage_score = max(selection.coverage_score, existing.coverage_score)
                    seen[key] = selection
            else:
                seen[key] = selection

        unique_selections = sorted(
            seen.values(),
            key=lambda selection: (
                selection.priority,
                -selection.coverage_score,
                selection.estimated_duration,
            ),
        )

        if max_tests:
            unique_selections = unique_selections[:max_tests]

        if max_duration:
            total_duration = 0.0
            filtered: list[SelectionItem] = []
            for selection in unique_selections:
                if total_duration + selection.estimated_duration <= max_duration:
                    filtered.append(selection)
                    total_duration += selection.estimated_duration
            unique_selections = filtered

        return unique_selections

    def _calculate_coverage(
        self, selections: list[SelectionItem], changed_entities: list[Entity]
    ) -> float:
        """Calculate coverage percentage for changed entities."""
        if not changed_entities:
            return 1.0

        covered_entities: set[str] = set()

        for selection in selections:
            with self._get_history_connection() as conn:
                cursor = conn.execute(
                    "SELECT entity_id FROM entity_coverage WHERE test_file = ?",
                    (selection.test_file,),
                )
                for row in cursor.fetchall():
                    covered_entities.add(row["entity_id"])

        changed_ids = {entity.entity_id for entity in changed_entities}
        covered_changed = changed_ids & covered_entities
        return len(covered_changed) / max(len(changed_ids), 1)

    def _ensure_coverage(
        self,
        current_selections: list[SelectionItem],
        changed_entities: list[Entity],
        min_coverage: float,
        max_tests: int | None,
        max_duration: float | None,
    ) -> list[SelectionItem]:
        """Ensure minimum coverage by adding more tests."""
        all_tests = self.discover_tests()
        current_ids = {f"{selection.test_file}::{selection.test_function or ''}" for selection in current_selections}

        for test in all_tests:
            if max_tests and len(current_selections) >= max_tests:
                break

            key = f"{test.test_file}::{test.test_function or ''}"
            if key in current_ids:
                continue

            if max_duration:
                current_duration = sum(selection.estimated_duration for selection in current_selections)
                if current_duration + test.estimated_duration > max_duration:
                    continue

            current_selections.append(
                SelectionItem(
                    test_file=test.test_file,
                    test_function=test.test_function,
                    selection_reason="Added to meet coverage requirements",
                    priority=5,
                    estimated_duration=test.estimated_duration,
                    coverage_score=0.3,
                    strategy="coverage_filler",
                )
            )
            current_ids.add(key)

            if self._calculate_coverage(current_selections, changed_entities) >= min_coverage:
                break

        return current_selections

    def _create_parallel_groups(self, selections: list[SelectionItem]) -> list[list[SelectionItem]]:
        """Create groups of tests that can run in parallel."""
        file_groups: dict[str, list[SelectionItem]] = {}
        for selection in selections:
            file_groups.setdefault(selection.test_file, []).append(selection)

        parallel_groups: list[list[SelectionItem]] = []
        target_duration = sum(selection.estimated_duration for selection in selections) / max(
            len(file_groups), 1
        )

        current_group: list[SelectionItem] = []
        current_duration = 0.0

        for file_selections in file_groups.values():
            file_duration = sum(selection.estimated_duration for selection in file_selections)

            if current_group and current_duration + file_duration > target_duration * 1.5:
                parallel_groups.append(current_group)
                current_group = []
                current_duration = 0.0

            current_group.extend(file_selections)
            current_duration += file_duration

        if current_group:
            parallel_groups.append(current_group)

        return parallel_groups
