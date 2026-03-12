"""Deployment configuration tests.

Validates that deployment files are portable and contain no hardcoded
developer-machine paths that would break installs on other hosts.
"""

from pathlib import Path

REPO_ROOT = Path(__file__).parents[2]
DEPLOYMENT_DIR = REPO_ROOT / "deployment"


def test_plist_has_no_hardcoded_paths():
    plist = (DEPLOYMENT_DIR / "com.sharedbrain.bos.plist").read_text()
    assert "/Volumes/" not in plist, "plist must not contain hardcoded /Volumes/ paths"
    assert "__BOS_ROOT__" in plist, "plist must use __BOS_ROOT__ placeholder"


def test_plist_uses_correct_daemon_path():
    plist = (DEPLOYMENT_DIR / "com.sharedbrain.bos.plist").read_text()
    assert "bos_daemon.py" in plist, "plist must reference bin/bos_daemon.py"
    assert "bos_daemon/main.py" not in plist, "plist must not reference old bos_daemon/main.py path"


def test_install_script_exists():
    assert (DEPLOYMENT_DIR / "install-launchd.sh").exists(), (
        "deployment/install-launchd.sh must exist"
    )


def test_install_script_is_executable_or_has_shebang():
    script = (DEPLOYMENT_DIR / "install-launchd.sh").read_text()
    assert script.startswith("#!/usr/bin/env bash"), (
        "install-launchd.sh must start with a bash shebang"
    )
    assert "__BOS_ROOT__" in script, (
        "install-launchd.sh must substitute __BOS_ROOT__ placeholder"
    )


def test_systemd_service_uses_correct_daemon_path():
    service = (DEPLOYMENT_DIR / "sharedbrain-bos.service").read_text()
    assert "bos_daemon.py" in service, "systemd service must reference bin/bos_daemon.py"
    assert "bos_daemon/main.py" not in service, (
        "systemd service must not reference old bos_daemon/main.py path"
    )
