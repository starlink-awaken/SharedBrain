#!/usr/bin/env python3
import os
import re
import sys
import json
from pathlib import Path
from collections import defaultdict

# Configuration
ROOT_DIR = Path(__file__).parent.parent.parent.absolute()
IGNORE_DIRS = {".git", ".obsidian", ".claude", "node_modules", ".trash", "Archive", "Superseded"}
IGNORE_FILES = {".DS_Store", ".gitignore"}

# ANSI Colors
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"

# Regex Patterns
# Code Block: ```...```
CODE_BLOCK_REGEX = re.compile(r"```[\s\S]*?```")
# Anchor: <a id="TYPE-SUBJECT-NAME"></a>
ANCHOR_REGEX = re.compile(r'<a\s+id="([^"]+)"\s*>\s*</a>')
# Link: [Text](Path#ID) or [Text](Path)
# We focus on explicit links.
# Markdown link: [text](target)
LINK_REGEX = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def get_files():
    md_files = []
    for root, dirs, files in os.walk(ROOT_DIR):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for file in files:
            if file.endswith(".md"):
                md_files.append(Path(root) / file)
    return md_files


def scan_anchors_and_links(files):
    # Map: AnchorID -> FilePath
    anchors = {}
    # List: (SourceFile, TargetPath, TargetID)
    links = []
    # Map: FilePath -> { 'in_degree': 0, 'out_degree': 0 }
    graph = defaultdict(lambda: {"in": 0, "out": 0, "anchors": [], "links": []})

    print(f"{BLUE}🔍 Scanning {len(files)} files...{RESET}")

    for file_path in files:
        rel_path = str(file_path.relative_to(ROOT_DIR))

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

                # Strip code blocks to avoid false positives in documentation
                content_no_code = CODE_BLOCK_REGEX.sub("", content)

                # Find Anchors
                for match in ANCHOR_REGEX.finditer(content_no_code):
                    anchor_id = match.group(1)
                    if anchor_id in anchors:
                        print(
                            f"{YELLOW}[WARN] Duplicate Anchor ID: {anchor_id} in {rel_path} (First seen in {anchors[anchor_id]}){RESET}"
                        )
                    anchors[anchor_id] = rel_path
                    graph[rel_path]["anchors"].append(anchor_id)

                # Find Links
                for match in LINK_REGEX.finditer(content_no_code):
                    link_text = match.group(1)
                    link_target = match.group(2)

                    # Ignore external links
                    if link_target.startswith(("http://", "https://", "mailto:")):
                        continue

                    # Parse target
                    if "#" in link_target:
                        path_part, id_part = link_target.split("#", 1)
                    else:
                        path_part, id_part = link_target, None

                    # Resolve path
                    # Handle empty path (same file)
                    if not path_part:
                        target_file = rel_path
                    else:
                        # Resolve relative path
                        # os.path.normpath joins base + relative
                        # But here we are processing text.
                        # We need to resolve it relative to the current file's directory.
                        try:
                            # If it's absolute path /... (not common in md)
                            if path_part.startswith("/"):
                                # Assume root
                                resolved = Path(path_part.lstrip("/")).resolve()
                            else:
                                resolved = (file_path.parent / path_part).resolve()

                            # Check if file exists
                            if not resolved.exists():
                                # Try decoding URL encoding if needed?
                                # For now assume standard paths
                                pass

                            # Get relative to root
                            try:
                                target_file = str(resolved.relative_to(ROOT_DIR))
                            except ValueError:
                                # Outside of root?
                                target_file = str(resolved)
                        except Exception:
                            target_file = path_part  # Keep as is if resolution fails

                    links.append(
                        {
                            "source": rel_path,
                            "target_file": target_file,
                            "target_id": id_part,
                            "raw": link_target,
                        }
                    )
                    graph[rel_path]["links"].append(link_target)

        except Exception as e:
            print(f"{RED}[ERR] Failed to read {rel_path}: {e}{RESET}")

    return anchors, links, graph


def analyze(anchors, links, graph):
    broken_links = []
    # Build graph connectivity
    # Ensure all file keys exist in graph

    for link in links:
        src = link["source"]
        tgt_file = link["target_file"]
        tgt_id = link["target_id"]

        # Validating existence
        target_exists = False
        target_path_obj = ROOT_DIR / tgt_file

        if target_path_obj.exists():
            target_exists = True

        if not target_exists:
            broken_links.append(f"{src} -> {tgt_file} (File not found)")
            continue

        # If ID is specified, check anchor
        if tgt_id:
            if tgt_id not in anchors:
                broken_links.append(f"{src} -> #{tgt_id} (Anchor not found in global registry)")
                # Note: This is a strict check. If ID is unique global, it's fine.
                # But usually links are file-specific.
                # Wait, if link is file.md#ID, does it mean ID must be in file.md?
                # The RFC says "Explicit Linking: ...[Text](path/to/file.md#ID_STRING)..."
                # And "Registry: ID -> DefinitionFile".
                # If I link to file.md#ID, and ID is in file2.md, is it valid?
                # Standard MD: file.md#ID means ID must be in file.md.
                # Synapse Protocol implies semantic IDs might be unique.
                # Let's verify if ID is in target file.

                # Check if anchor is registered to the target file
                if anchors.get(tgt_id) != tgt_file:
                    # It might be a mismatch
                    real_owner = anchors.get(tgt_id)
                    if real_owner:
                        broken_links.append(
                            f"{src} -> {tgt_file}#{tgt_id} (Anchor exists in {real_owner}, not {tgt_file})"
                        )
                    else:
                        broken_links.append(
                            f"{src} -> {tgt_file}#{tgt_id} (Anchor ID not found anywhere)"
                        )
            else:
                # Valid link
                pass

        # Update Graph Degrees
        # Source Out + 1
        graph[src]["out"] += 1
        # Target In + 1 (if target is tracked)
        # We need to normalize target_file string to match graph keys (rel_path)
        # It should already be relative from scan phase logic, but let's be safe.
        if tgt_file in graph:
            graph[tgt_file]["in"] += 1

    return broken_links


def report_islands(graph):
    islands = []
    for file, data in graph.items():
        # Ignore L0/Worldview etc as they are axioms (might not have input, but usually have output)
        # RFC says: "Any non-L0 doc with In=0 AND Out=0"
        if file.startswith("L0/"):
            continue

        if data["in"] == 0 and data["out"] == 0:
            islands.append(file)
    return islands


import argparse


def generate_mermaid(graph, links, output_path):
    print(f"{BLUE}🎨 Generating Knowledge Graph to {output_path}...{RESET}")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("graph TD\n")

        # Define styles
        f.write("    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;\n")
        f.write("    classDef island fill:#ffcccc,stroke:#ff0000,stroke-width:2px;\n")
        f.write("    classDef hub fill:#ccffcc,stroke:#00ff00,stroke-width:2px;\n")

        # Nodes
        for file, data in graph.items():
            # Sanitize ID
            node_id = re.sub(r"[^a-zA-Z0-9]", "_", file)
            label = os.path.basename(file)

            # Determine class
            node_class = ""
            if data["in"] == 0 and data["out"] == 0:
                node_class = ":::island"
            elif data["in"] + data["out"] > 10:
                node_class = ":::hub"

            f.write(f'    {node_id}["{label}"]{node_class}\n')

            # Click event (optional, for web viewers)
            # f.write(f"    click {node_id} \"{file}\"\n")

        # Edges
        for link in links:
            src = re.sub(r"[^a-zA-Z0-9]", "_", link["source"])
            tgt = re.sub(r"[^a-zA-Z0-9]", "_", link["target_file"])

            # Skip self loops for clarity?
            if src == tgt:
                continue

            # Strength
            if link["target_id"]:
                # Strong Link
                arrow = "==>"
                label = f"|{link['target_id']}|"
            else:
                # Weak Link
                arrow = "-->"
                label = ""

            f.write(f"    {src} {arrow}{label} {tgt}\n")

    print(f"{GREEN}✓ Graph saved.{RESET}")


def generate_json(graph, links, output_path):
    print(f"{BLUE}💾 Generating JSON report to {output_path}...{RESET}")
    data = {"nodes": graph, "edges": links}
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"{GREEN}✓ JSON saved.{RESET}")


def main():
    parser = argparse.ArgumentParser(description="SharedBrain Synapse Scanner")
    parser.add_argument("--graph", help="Output Mermaid graph to file")
    parser.add_argument("--json", help="Output JSON report to file")
    args = parser.parse_args()

    print(f"{BLUE}🧠 SharedBrain Synapse Scanner v1.1{RESET}")
    print(f"   Root: {ROOT_DIR}")

    files = get_files()
    anchors, links, graph = scan_anchors_and_links(files)

    print(f"{BLUE}📊 Analysis...{RESET}")
    broken = analyze(anchors, links, graph)
    islands = report_islands(graph)

    # Generate Graph if requested
    if args.graph:
        generate_mermaid(graph, links, args.graph)

    # Generate JSON if requested
    if args.json:
        generate_json(graph, links, args.json)

    # Report
    print(f"\n{BLUE}--- Report ---{RESET}")
    print(f"Files Scanned: {len(files)}")
    print(f"Anchors Found: {len(anchors)}")
    print(f"Links Found:   {len(links)}")

    if broken:
        print(f"\n{RED}❌ Broken Links ({len(broken)}):{RESET}")
        for b in broken[:10]:
            print(f"  - {b}")
        if len(broken) > 10:
            print(f"  ... and {len(broken) - 10} more")
    else:
        print(f"\n{GREEN}✅ No broken links detected.{RESET}")

    if islands:
        print(f"\n{YELLOW}🏝️  Islands Detected ({len(islands)}):{RESET}")
        print("  (Files with 0 incoming and 0 outgoing links)")
        for i in islands[:10]:
            print(f"  - {i}")
        if len(islands) > 10:
            print(f"  ... and {len(islands) - 10} more")
    else:
        print(f"\n{GREEN}✅ No islands detected.{RESET}")

    # Exit code
    if broken:
        sys.exit(1)


if __name__ == "__main__":
    main()
