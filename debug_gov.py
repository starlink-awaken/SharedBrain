import re


def check_frontmatter_debug(filepath):
    with open(filepath, "r") as f:
        content = f.read()

    lines = content.split("\n")
    has_frontmatter = len(lines) > 2 and lines[0].strip() == "---" and lines[1].strip() != "---"

    frontmatter_end = -1
    if has_frontmatter:
        for i, line in enumerate(lines[1:], 1):
            if line.strip() == "---":
                frontmatter_end = i
                break

    print(f"Has frontmatter: {has_frontmatter}")
    print(f"Frontmatter end line index: {frontmatter_end}")

    if has_frontmatter and frontmatter_end > 0:
        metadata_area = lines[frontmatter_end : min(frontmatter_end + 15, len(lines))]
        print("Checking lines:")
        for i, line in enumerate(metadata_area):
            print(f"{frontmatter_end + i}: {repr(line)}")
            if re.match(r"\*\*[A-Za-z]+\*\*:", line):
                print(f"MATCH FOUND: {line}")


check_frontmatter_debug(
    "/Users/xiamingxing/Library/Mobile Documents/com~apple~CloudDocs/SharedBrain/02-heaven/05-fabrication/architecture.md"
)
