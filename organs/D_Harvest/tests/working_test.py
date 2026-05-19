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
# Working Test ≡ Test
# 内涵 ≝ {Working, Test}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, WorkingTest)}
# 功能 ⊢ {Working_Test, Init_Working, Validate_Test}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---

"""
Working integration test for D-Harvest components
Uses D_Harvest underscore imports to avoid hyphenated directory issues
"""
import asyncio
import sys
import traceback
from collections.abc import Awaitable, Callable
from typing import TypeVar

from tests.unit.bootstrap import ensure_project_root_on_sys_path

T = TypeVar("T")

import httpx

# Add project root to path
ensure_project_root_on_sys_path()

from organs.D_Harvest.extractors.html_extractor import HtmlContentExtractor
from organs.D_Harvest.quality.gate import QualityGate
from organs.D_Harvest.sources.connectors.web import WebSourceConfig, WebSourceConnector

_HARVEST_WORKING_TEST_ERRORS = (
    AttributeError,
    ConnectionError,
    ImportError,
    LookupError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
    httpx.HTTPError,
)
_HARVEST_WORKING_TEST_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "builtins",
    "httpx",
    "organs.D_Harvest",
)


def _is_supported_working_test_error(error: BaseException) -> bool:
    module_name = type(error).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in _HARVEST_WORKING_TEST_SUPPORTED_ERROR_MODULE_PREFIXES
    )


async def _run_harvest_phase(
    action: Callable[[], Awaitable[T]],
    failure_message: str,
) -> T | None:
    try:
        return await action()
    except _HARVEST_WORKING_TEST_ERRORS as error:
        if not _is_supported_working_test_error(error):
            raise
        print(f"❌ {failure_message}: {error}")
        traceback.print_exc()
        return None


async def test_harvest_cycle() -> bool:
    """Test complete harvest cycle"""
    test_url = "https://example.com"

    print(f"🧪 Testing harvest for: {test_url}\n")

    # Phase 1: Fetch
    print("📡 Phase 1: Fetching content...")
    web_config = WebSourceConfig(url=test_url, timeout=5.0)
    connector = WebSourceConnector(web_config)

    raw = await _run_harvest_phase(connector.fetch, "Fetch failed")
    if raw is None:
        return False
    print(f"✅ Fetched {raw.metadata['content_length']} bytes")
    print(f"   Content-Type: {raw.content_type}")
    print(f"   Status: {raw.metadata['status_code']}")

    # Phase 2: Extract
    print("\n🔍 Phase 2: Extracting structured knowledge...")
    extractor = HtmlContentExtractor()

    knowledge = await _run_harvest_phase(
        lambda: extractor.extract(raw),
        "Extraction failed",
    )
    if knowledge is None:
        return False
    print(f"✅ Title: {knowledge.title}")
    print(f"✅ Body: {len(knowledge.body)} characters")
    print(f"   URI: {knowledge.uri}")

    # Phase 3: Quality Validation
    print("\n✅ Phase 3: Quality gate validation...")
    gate = QualityGate()

    validated = await _run_harvest_phase(
        lambda: gate.validate([knowledge]),
        "Quality validation failed",
    )
    if validated is None:
        return False
    if validated:
        v = validated[0]
        print(f"✅ Quality score: {v.quality_score:.2f}")
        print(f"   Reasons: {', '.join(v.validation_reasons)}")
    else:
        print("⚠️  Content did not pass quality gate")

    print("\n✅ Complete harvest cycle successful!")
    return True


async def main() -> int:
    """Run integration tests"""
    print("=" * 60)
    print("🧪 D-Harvest Integration Tests (via Import Shim)")
    print("=" * 60)

    try:
        success = await test_harvest_cycle()
    except _HARVEST_WORKING_TEST_ERRORS as error:
        if not _is_supported_working_test_error(error):
            raise
        print(f"\n❌ Test execution failed: {error}")
        traceback.print_exc()
        return 1

    print("\n" + "=" * 60)
    if success:
        print("✅ All tests passed!")
    else:
        print("❌ Tests failed")
    print("=" * 60)

    return 0 if success else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
