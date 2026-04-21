# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

TARGETS = (
    "organs/D_Cloud/organs/billing/models.py",
    "tests/unit/cloud/test_billing.py",
    "tests/unit/cloud/test_gateway.py",
)


def test_target_cloud_tests_do_not_use_datetime_utcnow() -> None:
    offenders: list[str] = []
    for relative_path in TARGETS:
        content = (ROOT / relative_path).read_text(encoding="utf-8")
        if "datetime.utcnow" in content:
            offenders.append(relative_path)

    assert offenders == [], f"datetime.utcnow() still present in: {offenders}"
