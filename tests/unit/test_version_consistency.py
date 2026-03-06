"""Test that version numbers are consistent across the project."""
import json
import re
from pathlib import Path

import tomllib


def test_pyproject_version_matches_version_json():
    root = Path(__file__).parent.parent.parent
    with open(root / "pyproject.toml", "rb") as f:
        pyproject = tomllib.load(f)
    with open(root / "version.json") as f:
        ver_json = json.load(f)
    assert pyproject["project"]["version"] == ver_json["version"]


def test_version_json_exists_and_valid():
    root = Path(__file__).parent.parent.parent
    with open(root / "version.json") as f:
        ver = json.load(f)
    assert "version" in ver
    assert re.match(r"\d+\.\d+\.\d+", ver["version"])
