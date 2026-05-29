# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

from bin.devtools.docs_alignment.doc_extractor import DeclarationType, DocStatementExtractor


def test_doc_extractor_ignores_generic_section_heading_as_component(tmp_path: Path) -> None:
    doc_path = tmp_path / "developer-guide.md"
    doc_path.write_text(
        "# Developer Guide\n\n## Installation & Setup\n\n### Prerequisites\n\n- Python 3.13\n",
        encoding="utf-8",
    )

    ast = DocStatementExtractor().extract_from_file(doc_path)

    component_names = [decl.name for decl in ast.declarations if decl.type is DeclarationType.COMPONENT]
    assert component_names == []


def test_doc_extractor_ignores_capability_bullet_as_interface_signature(tmp_path: Path) -> None:
    doc_path = tmp_path / "tutorial.md"
    doc_path.write_text(
        "# Tutorial\n\nCapabilities:\n- pandas (expert)\n- numpy (intermediate)\n",
        encoding="utf-8",
    )

    ast = DocStatementExtractor().extract_from_file(doc_path)

    interface_names = [decl.name for decl in ast.declarations if decl.type is DeclarationType.INTERFACE]
    assert interface_names == []


def test_doc_extractor_ignores_research_topic_heading_as_component(tmp_path: Path) -> None:
    doc_path = tmp_path / "research.md"
    doc_path.write_text(
        "# Research\n\n## Future Research Directions\n\n### DeerFlow\n- Enhanced sub-agent coordination\n",
        encoding="utf-8",
    )

    ast = DocStatementExtractor().extract_from_file(doc_path)

    component_names = [decl.name for decl in ast.declarations if decl.type is DeclarationType.COMPONENT]
    assert component_names == []


def test_doc_extractor_ignores_metric_bullet_as_interface_signature(tmp_path: Path) -> None:
    doc_path = tmp_path / "monitoring.md"
    doc_path.write_text(
        "# Monitoring\n\n# 存储指标\n- storage_items_total (Gauge)\n",
        encoding="utf-8",
    )

    ast = DocStatementExtractor().extract_from_file(doc_path)

    interface_names = [decl.name for decl in ast.declarations if decl.type is DeclarationType.INTERFACE]
    assert interface_names == []
