from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Summary: Regression tests for D-Logos document event publication seams
---
"""

from pathlib import Path

from organs.D_Logos.organs.document import BaseDocument, DocumentMetadata, Reference


class _DummyDocument(BaseDocument):
    def __init__(
        self,
        path: Path,
        update_event_notifier=None,
        timeline: list[tuple[str, Path]] | None = None,
    ) -> None:
        super().__init__(path, update_event_notifier=update_event_notifier)
        self.timeline = timeline if timeline is not None else []

    @property
    def language(self) -> str:
        return "dummy"

    def _load_metadata(self) -> DocumentMetadata:
        return DocumentMetadata(path=self.path)

    def extract_references(self) -> list[Reference]:
        return []

    def save(self) -> None:
        self.timeline.append(("save", self.path))


def test_update_metadata_uses_injected_notifier_around_save(tmp_path) -> None:
    timeline: list[tuple[str, Path]] = []

    def notifier(stage: str, path: Path) -> None:
        timeline.append((stage, path))

    doc = _DummyDocument(
        tmp_path / "doc.md",
        update_event_notifier=notifier,
        timeline=timeline,
    )
    metadata = DocumentMetadata(
        path=doc.path,
        doc_type="Doc",
        status="ACTIVE",
        version="1.0.0",
        owner="@tester",
        authority="tests/unit/organs/D-Logos/test_document.py",
    )

    doc.update_metadata(metadata)

    assert doc.metadata is metadata
    assert [step for step, _ in timeline] == ["before", "save", "after"]
    assert [path for _, path in timeline] == [doc.path, doc.path, doc.path]
