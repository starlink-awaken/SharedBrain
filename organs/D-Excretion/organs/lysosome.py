"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

import json
import logging
import os
import shutil
from pathlib import Path

import sys
import uuid

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):
    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""
        def __init__(self, metadata_path: str = "unknown"):
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")

        def __init__(self, metadata_path: str = "unknown"):
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = str(uuid.uuid4())
            self.status = "INITIALIZING"
            self.energy_consumed = 0.0
            self._security_gateway = None

        def initialize(self) -> None:
            self.status = "ACTIVE"

        def shutdown(self) -> None:
            self.status = "SHUTDOWN"

        def call(self, action: str, params=None):
            return {"status": "ok", "action": action}



_log = logging.getLogger(__name__)


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Excretion_Organ ≡ Cleanup_System
# 内涵 ≝ {Clean, Archive, Purge}
# 外延 ≝ {e | e ∈ D-Excretion ∧ cleans(e, System)}
# 功能 ⊢ {CleanResources, ArchiveData, PurgeObsolete}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Constraint: "[!!] REALIZED_SUBSTANCE"
---
"""


class Lysosome(BaseMembrane):
    """[!!] B-OS 溶酶体：负责遗产文件的物理吞噬、消化跟踪与凋亡处理"""

    def __init__(self, root=None):
        super().__init__(metadata_path="organs/D-Excretion/organs/lysosome.py")
        self.root = Path(root or os.environ.get("BOS_ROOT", os.getcwd()))
        self.excrete_dir = self.root / "06-Excrete/02-archive/digested_legacy"
        self.excrete_dir.mkdir(parents=True, exist_ok=True)
        self.state_file = self.root / "05-Memory/02-state/digestion_state.json"
        self._init_state()

    def _init_state(self):
        if not self.state_file.exists():
            self.state_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.state_file, "w", encoding="utf-8") as f:
                json.dump({"digested": [], "syntheses": []}, f, indent=4)

    def scan_target(self, directory):
        """[!] 扫描目标目录，返回待消化的文件列表"""
        target_path = self.root / directory
        if not target_path.exists():
            return []

        legacy_files = []
        # 这里我们避免扫描已经被明确为 V5+ 标准的文件，寻找旧文件
        for file_path in target_path.rglob("*.md"):
            if "06-Excrete" in str(file_path):
                continue

            try:
                with open(file_path, encoding="utf-8") as f:
                    content = f.read(500)
                    if "Version: 5." not in content and "Version: 6." not in content:
                        legacy_files.append(str(file_path.relative_to(self.root)))
            except Exception:
                pass
        return legacy_files

    def apoptosis(self, file_path, synthesis_tag):
        """[!!] 凋亡：将物理文件移动到排泄脉轮，并记录其精神已被吸收"""
        source = self.root / file_path
        if not source.exists():
            return False, "File not found."

        target = self.excrete_dir / source.name
        # 处理重名
        if target.exists():
            target = self.excrete_dir / f"{source.stem}_{synthesis_tag}{source.suffix}"

        shutil.move(str(source), str(target))

        # 记录状态
        with open(self.state_file, encoding="utf-8") as f:
            state = json.load(f)
        state["digested"].append(
            {
                "original_path": file_path,
                "synthesis_tag": synthesis_tag,
                "apoptosis_path": str(target.relative_to(self.root)),
            }
        )
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=4)

        print(f"🦠 [Lysosome] 物理凋亡完成: {file_path} -> 精神已升华为 [{synthesis_tag}]")
        return True, str(target)


# 实例化全局溶酶体
Lyso = Lysosome()

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "scan" and len(sys.argv) > 2:
            files = Lyso.scan_target(sys.argv[2])
            for f in files:
                print(f)
        elif cmd == "apoptosis" and len(sys.argv) > 3:
            Lyso.apoptosis(sys.argv[2], sys.argv[3])
