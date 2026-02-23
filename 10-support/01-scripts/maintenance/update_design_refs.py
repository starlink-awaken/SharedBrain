import os

def update_design_refs(root_dir="."):
    mapping = {
        "06-context/30-areas/design/aesthetic-alignment-guide.md": "06-context/30-areas/design/aesthetic-alignment-guide.md",
        "06-context/30-areas/design/holistic-dashboard-concept.md": "06-context/30-areas/design/holistic-dashboard-concept.md",
        "06-context/30-areas/design/interaction-design-framework.md": "06-context/30-areas/design/interaction-design-framework.md",
        "06-context/30-areas/design/visual-prism-creative-proposal.md": "06-context/30-areas/design/visual-prism-creative-proposal.md",
        "06-context/30-areas/rfc/": "06-context/30-areas/rfc/", # Just in case some lingering ones
    }
    
    for dirpath, dirnames, filenames in os.walk(root_dir):
        if ".git" in dirpath or ".venv" in dirpath or "__pycache__" in dirpath:
            continue
            
        for filename in filenames:
            if filename.endswith((".md", ".py", ".yaml", ".json", ".txt")):
                path = os.path.join(dirpath, filename)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        content = f.read()
                    
                    new_content = content
                    for old, new in mapping.items():
                        new_content = new_content.replace(old, new)
                    
                    if new_content != content:
                        with open(path, "w", encoding="utf-8") as f:
                            f.write(new_content)
                        print(f"Updated design refs in {path}")
                except Exception as e:
                    print(f"Error processing {path}: {e}")

if __name__ == "__main__":
    update_design_refs()
