import os
from typing import List, Set


class RBACManager:
    def __init__(self):
        self.roles = {
            "@Prime": {"permissions": {"*"}},
            "High-Privilege": {"permissions": {"reboot", "purge-cache", "seal-l0", "migrate"}},
            "Standard": {"permissions": {"status", "read"}},
        }

    def check_permission(self, role_id: str, action: str) -> bool:
        if role_id not in self.roles:
            return False

        permissions = self.roles[role_id]["permissions"]
        return "*" in permissions or action in permissions


if __name__ == "__main__":
    rbac = RBACManager()
    print(f"Prime can reboot: {rbac.check_permission('@Prime', 'reboot')}")
    print(f"Standard can reboot: {rbac.check_permission('Standard', 'reboot')}")
