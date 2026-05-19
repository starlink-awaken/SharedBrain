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
# Simple Test ≡ Test
# 内涵 ≝ {Simple, Test}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SimpleTest)}
# 功能 ⊢ {Simple_Test, Init_Simple, Validate_Test}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---

"""
Simple integration test for D-Harvest components
Uses direct imports to avoid hyphenated directory name issues
"""
import asyncio
import sys

from tests.unit.bootstrap import ensure_project_root_on_sys_path

# Direct imports to bypass Python module naming issues
ensure_project_root_on_sys_path()

from organs.D_Harvest.extractors.html_extractor import HtmlContentExtractor
from organs.D_Harvest.sources.connectors.web import WebSourceConfig, WebSourceConnector


async def test_harvest_cycle() -> bool:
    """Test complete harvest cycle"""
    test_url = "https://example.com"

    print(f"Testing harvest for: {test_url}\n")

    # Phase 1: Fetch
    print("Phase 1: Fetching...")
    web_config = WebSourceConfig(url=test_url, timeout=5.0)
    connector = WebSourceConnector(web_config)

    try:
        raw = await connector.fetch()
        print(f"✅ Fetched {raw.metadata['content_length']} bytes")
    except Exception as e:  # noqa: BLE001
        print(f"❌ Fetch failed: {e}")
        return False

    # Phase 2: Extract
    print("\nPhase 2: Extracting...")
    extractor = HtmlContentExtractor()

    try:
        knowledge = await extractor.extract(raw)
        print(f"✅ Title: {knowledge.title}")
        print(f"✅ Body: {len(knowledge.body)} chars")
    except Exception as e:  # noqa: BLE001
        print(f"❌ Extract failed: {e}")
        return False

    print("\n✅ Harvest cycle successful!")
    return True


if __name__ == "__main__":
    success = asyncio.run(test_harvest_cycle())
    sys.exit(0 if success else 1)
