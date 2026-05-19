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
# Dynamic Test ≡ Test
# 内涵 ≝ {Dynamic, Test}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DynamicTest)}
# 功能 ⊢ {Dynamic_Test, Init_Dynamic, Validate_Test}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---

"""
Dynamic import test for D-Harvest components
Works around hyphenated directory names using importlib
"""
import asyncio
import importlib.util
import sys
from pathlib import Path
from types import ModuleType


def import_module_from_path(module_name: str, file_path: Path) -> ModuleType:
    """Import a module from a file path"""
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None:
        raise ImportError(f"Could not load spec for {module_name} from {file_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    if spec.loader:
        spec.loader.exec_module(module)
    return module


async def test_harvest_cycle() -> bool:
    """Test complete harvest cycle using dynamic imports"""

    # Import modules dynamically - fix path calculation
    project_root = Path(__file__).parent.parent.parent.parent
    web_connector_path = project_root / "organs/D-Harvest/sources/connectors/web.py"
    html_extractor_path = project_root / "organs/D-Harvest/extractors/html_extractor.py"

    web_module = import_module_from_path("web_connector", web_connector_path)
    extractor_module = import_module_from_path("html_extractor", html_extractor_path)

    print("Testing D-Harvest components...\n")

    # Test URL
    test_url = "https://example.com"

    # Phase 1: Fetch
    print("Phase 1: Fetching web content...")
    web_config = web_module.WebSourceConfig(url=test_url, timeout=5.0)
    connector = web_module.WebSourceConnector(web_config)

    try:
        raw = await connector.fetch()
        print(f"✅ Fetched {raw.metadata['content_length']} bytes")
        print(f"   Status: {raw.metadata['status_code']}")
    except Exception as e:  # noqa: BLE001
        print(f"❌ Fetch failed: {e}")
        return False

    # Phase 2: Extract
    print("\nPhase 2: Extracting structured knowledge...")
    extractor = extractor_module.HtmlContentExtractor()

    try:
        knowledge = await extractor.extract(raw)
        print(f"✅ Title: {knowledge.title}")
        print(f"✅ Body length: {len(knowledge.body)} characters")
        print(f"   URI: {knowledge.uri}")
    except Exception as e:  # noqa: BLE001
        print(f"❌ Extraction failed: {e}")
        import traceback

        traceback.print_exc()
        return False

    print("\n✅ Harvest cycle successful!")
    return True


async def test_quality_gate() -> bool:
    """Test quality gate with dynamic imports"""

    project_root = Path(__file__).parent.parent.parent.parent
    gate_path = project_root / "organs/D-Harvest/quality/gate.py"
    base_path2 = project_root / "organs/D-Harvest/extractors/base.py"

    gate_module = import_module_from_path("quality_gate", gate_path)
    base_module = import_module_from_path("base_extractor", base_path2)

    print("\nTesting Quality Gate...")

    gate = gate_module.QualityGate()

    # Create test knowledge
    test_knowledge = base_module.StructuredKnowledge(
        title="Test Article",
        body="This is a test article with sufficient content to pass quality validation. " * 5,
        uri="test://example",
        metadata={"source": "test"},
    )

    validated = await gate.validate([test_knowledge])

    print(f"✅ Validated {len(validated)} items")
    for v in validated:
        print(f"   - {v.knowledge.title}: quality={v.quality_score:.2f}")

    return len(validated) > 0


async def main() -> int:
    """Run all tests"""
    print("=" * 60)
    print("🧪 D-Harvest Component Tests")
    print("=" * 60)

    success = True

    # Test 1: Harvest cycle
    if not await test_harvest_cycle():
        success = False

    # Test 2: Quality gate
    if not await test_quality_gate():
        success = False

    print("\n" + "=" * 60)
    if success:
        print("✅ All tests passed!")
    else:
        print("❌ Some tests failed")
    print("=" * 60)

    return 0 if success else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
