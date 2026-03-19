# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---
from __future__ import annotations

"""
Integration tests for D-Harvest components
Tests WebSourceConnector and HtmlContentExtractor together
"""
import asyncio
import sys
from pathlib import Path

# Add organs directory to path
organs_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(organs_root))

from organs.D_Harvest.extractors.html_extractor import ExtractionConfig, HtmlContentExtractor
from organs.D_Harvest.sources.connectors.web import WebSourceConfig, WebSourceConnector


async def test_end_to_end_harvest():
    """Test complete harvest cycle: fetch + extract"""

    # Test URL - use a reliable, simple page
    test_url = "https://example.com"

    print(f"🧪 Testing harvest cycle for: {test_url}")

    # Phase 1: Fetch
    print("\n📡 Phase 1: Fetching content...")
    web_config = WebSourceConfig(url=test_url, timeout=5.0)
    connector = WebSourceConnector(web_config)

    try:
        raw_content = await connector.fetch()
        print(f"✅ Fetched {raw_content.metadata['content_length']} bytes")
        print(f"   Content-Type: {raw_content.content_type}")
        print(f"   Status: {raw_content.metadata['status_code']}")

    except Exception as e:  # noqa: BLE001
        print(f"❌ Fetch failed: {e}")
        return False

    # Phase 2: Extract
    print("\n🔍 Phase 2: Extracting structured knowledge...")
    extractor = HtmlContentExtractor(ExtractionConfig())

    try:
        knowledge = await extractor.extract(raw_content)
        print("✅ Extracted successfully")
        print(f"   Title: {knowledge.title}")
        print(f"   Body length: {len(knowledge.body)} chars")
        print(f"   URI: {knowledge.uri}")

    except Exception as e:  # noqa: BLE001
        print(f"❌ Extraction failed: {e}")
        return False

    # Phase 3: Validate
    print("\n✅ Phase 3: Validation")
    assert len(knowledge.title) > 0, "Title should not be empty"
    assert len(knowledge.body) > 50, "Body should have meaningful content"
    assert knowledge.uri == test_url, "URI should match"

    print("✅ All assertions passed!")
    return True


async def test_quality_gate():
    """Test quality gate validation"""
    from organs.D_Harvest.quality.gate import QualityGate

    print("\n🧪 Testing Quality Gate...")

    gate = QualityGate()

    # Create test knowledge items
    test_items = [
        {
            'title': 'Valid Article',
            'body': 'This is a valid article with sufficient content. ' * 10,
            'uri': 'test://1',
            'metadata': {'source': 'test'}
        },
        {
            'title': 'Short',
            'body': 'Too short',
            'uri': 'test://2',
            'metadata': {}
        }
    ]

    from organs.D_Harvest.extractors.base import StructuredKnowledge
    knowledge_items = [
        StructuredKnowledge(**item) for item in test_items
    ]

    validated = await gate.validate(knowledge_items)

    print(f"✅ Quality gate validated {len(validated)}/{len(knowledge_items)} items")
    for v in validated:
        print(f"   - {v.knowledge.title}: {v.quality_score:.2f}")

    return True


async def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 D-Harvest Integration Tests")
    print("=" * 60)

    success = True

    # Test 1: End-to-end harvest
    if not await test_end_to_end_harvest():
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
