# ---
# Type: Test
# Status: ACTIVE
# Version: 1.0.0
# Owner: "@Copilot"
# Layer: tests/unit
# Summary: Guards the deployment Dockerfile against reinstalling the repository root package.
# Authority: deployment/Dockerfile
# ---
from __future__ import annotations

from pathlib import Path


def test_deployment_dockerfile_does_not_install_repository_root_package() -> None:
    dockerfile = (Path(__file__).resolve().parents[2] / "deployment" / "Dockerfile").read_text(
        encoding="utf-8"
    )

    assert "pip install --no-cache-dir --no-deps -e ." not in dockerfile
    assert "pip install --no-cache-dir --no-deps ." not in dockerfile
