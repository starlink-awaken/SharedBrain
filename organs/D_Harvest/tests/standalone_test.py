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
# Standalone Test ≡ Test
# 内涵 ≝ {Standalone, Test}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, StandaloneTest)}
# 功能 ⊢ {Standalone_Test, Init_Standalone, Validate_Test}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---

"""
Standalone integration test - bypasses all Python import issues
Loads modules directly from files using exec()
"""
import asyncio
import sys
from pathlib import Path
from types import ModuleType


def load_module_from_file(module_name: str, file_path: Path) -> ModuleType:
    """Load a Python module from a file path using exec"""
    with open(file_path) as f:
        code = f.read()

    # Create module namespace
    module = type(sys)(module_name)
    sys.modules[module_name] = module

    # Execute the module code in the module's namespace
    exec(code, module.__dict__)
    return module


async def test_harvest_cycle() -> bool:
    """Test complete harvest cycle with direct module loading"""

    # Get correct paths
    test_dir = Path(__file__).parent
    harvest_root = test_dir.parent

    # Load base types first
    base_path = harvest_root / "extractors/base.py"
    base_module = load_module_from_file("base", base_path)

    # Load web connector
    web_path = harvest_root / "sources/connectors/web.py"

    # Read and prepare web connector code (fix imports)
    with open(web_path) as f:
        web_code = f.read()

    # Replace relative imports with references to loaded modules
    web_code = web_code.replace(
        "from organs.D_Harvest.sources.connectors import", "# Imports fixed below"
    )

    # Execute web connector
    web_module = type(sys)("web_connector")
    sys.modules["web_connector"] = web_module

    # Inject required dependencies
    exec("from base import ISourceConnector, RawContent", base_module.__dict__)
    web_module.__dict__.update(base_module.__dict__)

    exec(web_code, web_module.__dict__)

    print("🧪 Testing D-Harvest Web Connector\n")

    # Test URL
    test_url = "https://example.com"

    # Create connector instance
    WebSourceConfig = web_module.WebSourceConfig
    WebSourceConnector = web_module.WebSourceConnector

    config = WebSourceConfig(url=test_url, timeout=5.0)
    connector = WebSourceConnector(config)

    # Phase 1: Fetch
    print("📡 Phase 1: Fetching web content...")
    try:
        raw = await connector.fetch()
        print(f"✅ Fetched {raw.metadata['content_length']} bytes")
        print(f"   Status: {raw.metadata['status_code']}")
        print(f"   Content-Type: {raw.content_type}")
    except Exception as e:  # noqa: BLE001
        print(f"❌ Fetch failed: {e}")
        import traceback

        traceback.print_exc()
        return False

    # Phase 2: Extract
    print("\n🔍 Phase 2: Extracting structured knowledge...")

    # Load HTML extractor
    extractor_path = harvest_root / "extractors/html_extractor.py"
    with open(extractor_path) as f:
        extractor_code = f.read()

    # Fix imports
    extractor_code = extractor_code.replace(
        "from organs.D_Harvest.extractors.base import", "# Imports fixed below"
    )

    extractor_module = type(sys)("html_extractor")
    sys.modules["html_extractor"] = extractor_module
    extractor_module.__dict__.update(base_module.__dict__)

    exec(extractor_code, extractor_module.__dict__)

    HtmlContentExtractor = extractor_module.HtmlContentExtractor

    extractor = HtmlContentExtractor()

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
    """Test quality gate validation"""

    # Get correct paths
    test_dir = Path(__file__).parent
    harvest_root = test_dir.parent

    # Load base module
    base_path = harvest_root / "extractors/base.py"
    base_module = load_module_from_file("base", base_path)

    # Load quality gate
    gate_path = harvest_root / "quality/gate.py"
    with open(gate_path) as f:
        gate_code = f.read()

    # Fix imports
    gate_code = gate_code.replace("from ..extractors.base import StructuredKnowledge", "")
    gate_code = gate_code.replace("from .rules import", "# Rules imported inline")

    gate_module = type(sys)("quality_gate")
    sys.modules["quality_gate"] = gate_module
    gate_module.__dict__.update(base_module.__dict__)

    # Load rules
    rules_path = harvest_root / "quality/rules.py"
    rules_module = load_module_from_file("quality_rules", rules_path)
    gate_module.__dict__.update(rules_module.__dict__)

    exec(gate_code, gate_module.__dict__)

    print("\n🧪 Testing Quality Gate")

    gate = gate_module.QualityGate()
    StructuredKnowledge = base_module.StructuredKnowledge

    # Create test knowledge
    test_knowledge = StructuredKnowledge(
        title="Test Article",
        body="This is a valid test article with sufficient content. " * 10,
        uri="test://example",
        metadata={"source": "test"},
    )

    try:
        validated = await gate.validate([test_knowledge])
        print(f"✅ Validated {len(validated)} items")
        for v in validated:
            print(f"   - {v.knowledge.title}: quality={v.quality_score:.2f}")
        return len(validated) > 0
    except Exception as e:  # noqa: BLE001
        print(f"❌ Quality gate failed: {e}")
        import traceback

        traceback.print_exc()
        return False


async def main() -> int:
    """Run all tests"""
    print("=" * 60)
    print("🧪 D-Harvest Standalone Integration Tests")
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
