import os
import re

def update_references(root_dir="."):
    mapping = {
        "06-context/20-projects": "06-context/20-projects",
        "06-context/20-projects": "06-context/20-projects",
        "06-context/10-inbox": "06-context/10-inbox",
        "06-context/10-inbox": "06-context/10-inbox",
        "06-context/30-areas/rfc": "06-context/30-areas/rfc",
        "06-context/20-projects/todos": "06-context/20-projects/todos",
        "06-context/30-areas/capabilities": "06-context/30-areas/capabilities",
        "06-context/30-areas/automation": "06-context/30-areas/automation",
        "06-context/90-archives/weekly": "06-context/90-archives/weekly",
        "06-context/90-archives/releases": "06-context/90-archives/releases",
        "06-context/20-projects/rfc_active": "06-context/20-projects/rfc_active"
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
                        print(f"Updated references in {path}")
                except Exception as e:
                    print(f"Error processing {path}: {e}")

if __name__ == "__main__":
    update_references()
