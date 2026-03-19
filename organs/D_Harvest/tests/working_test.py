# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---
from __future__ import annotations

"""
Working integration test for D-Harvest components
Uses the D_Harvest import shim to avoid hyphenated directory issues
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

# Use the import shim
from organs.D_Harvest import HtmlContentExtractor, QualityGate, WebSourceConfig, WebSourceConnector


async def test_harvest_cycle():
    """Test complete harvest cycle"""
    test_url = "https://example.com"

    print(f"🧪 Testing harvest for: {test_url}\n")

    # Phase 1: Fetch
    print("📡 Phase 1: Fetching content...")
    web_config = WebSourceConfig(url=test_url, timeout=5.0)
    connector = WebSourceConnector(web_config)

    try:
        raw = await connector.fetch()
        print(f"✅ Fetched {raw.metadata['content_length']} bytes")
        print(f"   Content-Type: {raw.content_type}")
        print(f"   Status: {raw.metadata['status_code']}")
    except Exception as e:  # noqa: BLE001
        print(f"❌ Fetch failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Phase 2: Extract
    print("\n🔍 Phase 2: Extracting structured knowledge...")
    extractor = HtmlContentExtractor()

    try:
        knowledge = await extractor.extract(raw)
        print(f"✅ Title: {knowledge.title}")
        print(f"✅ Body: {len(knowledge.body)} characters")
        print(f"   URI: {knowledge.uri}")
    except Exception as e:  # noqa: BLE001
        print(f"❌ Extraction failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Phase 3: Quality Validation
    print("\n✅ Phase 3: Quality gate validation...")
    gate = QualityGate()

    try:
        validated = await gate.validate([knowledge])
        if validated:
            v = validated[0]
            print(f"✅ Quality score: {v.quality_score:.2f}")
            print(f"   Reasons: {', '.join(v.validation_reasons)}")
        else:
            print("⚠️  Content did not pass quality gate")
    except Exception as e:  # noqa: BLE001
        print(f"❌ Quality validation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    print("\n✅ Complete harvest cycle successful!")
    return True


async def main():
    """Run integration tests"""
    print("=" * 60)
    print("🧪 D-Harvest Integration Tests (via Import Shim)")
    print("=" * 60)

    try:
        success = await test_harvest_cycle()

        print("\n" + "=" * 60)
        if success:
            print("✅ All tests passed!")
        else:
            print("❌ Tests failed")
        print("=" * 60)

        return 0 if success else 1

    except Exception as e:  # noqa: BLE001
        print(f"\n❌ Test execution failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
