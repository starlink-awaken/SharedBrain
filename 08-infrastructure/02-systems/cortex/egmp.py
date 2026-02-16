"""
EGMP Protocol Engine (The Methodology Engine)
Location: 08-infrastructure/02-systems/cortex/egmp.py
Description: Parses EGMP RFCs into executable protocol objects.
"""

import os
import re
import yaml
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class Protocol:
    id: str
    name: str
    path: Path
    status: str
    triggers: List[str] = field(default_factory=list)
    mechanisms: List[str] = field(default_factory=list)
    outputs: List[str] = field(default_factory=list)


class EGMPEngine:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.protocols: Dict[str, Protocol] = {}
        # Scan paths for protocols
        self.scan_paths = [
            self.root_dir / "06-context/01-rfc/active",
            self.root_dir / "04-governance/03-protocols",
            self.root_dir / "04-governance/02-standards",
        ]

    def load_protocols(self):
        """
        Scan active RFCs and Governance docs for EGMP protocols.
        """
        print("[EGMP] Loading Protocols...")

        count = 0
        for scan_path in self.scan_paths:
            if not scan_path.exists():
                # print(f"[EGMP] Warning: Scan path {scan_path} not found.")
                continue

            for root, _, files in os.walk(scan_path):
                for file in files:
                    if not file.endswith(".md"):
                        continue

                    # Skip non-protocol files in RFC folder if they don't start with rfc--
                    # But in governance folder, we want all .md files that look like protocols
                    if "06-context" in str(scan_path) and not file.startswith("rfc--"):
                        continue

                    path = Path(root) / file
                    protocol = self._parse_protocol(path)
                    if protocol:
                        self.protocols[protocol.id] = protocol
                        count += 1

        print(f"[EGMP] Loaded {count} protocols.")

    def _parse_protocol(self, path: Path) -> Optional[Protocol]:
        try:
            content = path.read_text(encoding="utf-8")

            # Extract Frontmatter
            match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
            frontmatter = {}
            if match:
                try:
                    frontmatter = yaml.safe_load(match.group(1))
                except:
                    pass

            # Fallback ID generation
            pid = frontmatter.get("ID")
            if not pid:
                # Try to generate ID from filename (e.g. backup-restore -> BRP)
                # For now, just use UPPERCASE filename stem
                pid = path.stem.upper()

            status = frontmatter.get("Status", "UNKNOWN")

            # Extract Title
            title_match = re.search(r"^#\s+(.*)", content, re.MULTILINE)
            name = title_match.group(1) if title_match else path.stem

            protocol = Protocol(id=pid, name=name, path=path, status=status)

            # Extract Triggers (Section 2.1 or similar)
            # Heuristic: Look for "触发条件" or "Trigger"
            # Improved regex to handle different section numbering
            trigger_section = re.search(
                r"##\s+(?:[\d\.]+\s*)?(?:触发条件|Trigger).*?\n((?:- .*?\n)+)",
                content,
                re.IGNORECASE | re.DOTALL,
            )
            if trigger_section:
                triggers = re.findall(r"-\s+(.*)", trigger_section.group(1))
                protocol.triggers = [t.strip() for t in triggers]

            # Extract Mechanisms (Section 2)
            mech_section = re.search(
                r"##\s+(?:[\d\.]+\s*)?(?:机制|Mechanism).*?\n((?:- .*?\n)+)",
                content,
                re.IGNORECASE | re.DOTALL,
            )
            if mech_section:
                mechs = re.findall(r"-\s+(.*)", mech_section.group(1))
                protocol.mechanisms = [m.strip() for m in mechs]

            # Extract Outputs (Section 2.2)
            out_section = re.search(
                r"##\s+(?:[\d\.]+\s*)?(?:产出物|Output).*?\n((?:- .*?\n)+)",
                content,
                re.IGNORECASE | re.DOTALL,
            )
            if out_section:
                outs = re.findall(r"-\s+(.*)", out_section.group(1))
                protocol.outputs = [o.strip() for o in outs]

            return protocol

        except Exception as e:
            print(f"[EGMP] Error parsing {path.name}: {e}")
            return None

    def get_protocol(self, pid: str) -> Optional[Protocol]:
        return self.protocols.get(pid)

    def list_protocols(self) -> List[str]:
        return list(self.protocols.keys())


if __name__ == "__main__":
    # Test run
    # Correct root path calculation:
    # This file is in 08-infrastructure/02-systems/cortex/
    # Root is ../../../..
    current_file = Path(__file__).resolve()
    root = current_file.parents[3]

    engine = EGMPEngine(root)
    engine.load_protocols()

    print("\n[EGMP] Sample Protocols:")
    for pid in list(engine.protocols.keys())[:5]:
        p = engine.get_protocol(pid)
        print(f"- {p.id}: {p.name}")
        print(f"  Triggers: {p.triggers}")
        print(f"  Outputs: {p.outputs}")
