import os
import shutil
import glob

moves = [
    # 00-origin
    ("00-origin/08-legacy", "00-origin/08-legacy"),
    ("00-origin/07-values", "00-origin/07-values"),
    ("00-origin/06-blueprint", "00-origin/06-blueprint"),
    ("00-origin/05-identity", "00-origin/05-identity"),
    ("00-origin/04-emergent-patterns", "00-origin/04-emergent-patterns"),

    # 04-governance
    ("04-governance/06-hive-org", "04-governance/06-hive-org"),
    ("04-governance/05-operations", "04-governance/05-operations"),
    ("04-governance/03-standards", "04-governance/03-standards"),
    ("04-governance/02-protocols", "04-governance/02-protocols"),
    ("04-governance/02-protocols", "04-governance/02-protocols"),

    # 06-context
    ("06-context/90-archives/releases", "06-context/90-archives/releases"),
    ("06-context/90-archives/weekly", "06-context/90-archives/weekly"),
    ("06-context/30-areas/automation", "06-context/30-areas/automation"),
    ("06-context/10-inbox", "06-context/10-inbox"),
    ("06-context/30-areas/capabilities", "06-context/30-areas/capabilities"),
    ("06-context/10-inbox", "06-context/10-inbox"),
    ("06-context/20-projects", "06-context/20-projects"),
    ("06-context/20-projects", "06-context/20-projects"),

    # 07-memory
    ("07-memory/12-archive", "07-memory/12-archive"),
    ("07-memory/12-archive", "07-memory/12-archive"),
    ("07-memory/11-backups", "07-memory/11-backups"),
    ("07-memory/10-evidence", "07-memory/10-evidence"),
    ("07-memory/09-audit", "07-memory/09-audit"),
    ("07-memory/08-dialectic", "07-memory/08-dialectic"),
    ("07-memory/07-ideas", "07-memory/07-ideas"),
    ("07-memory/06-learnings", "07-memory/06-learnings"),
    ("07-memory/04-sqlite", "07-memory/04-sqlite"),
    ("07-memory/03-vector", "07-memory/03-vector"),
    ("07-memory/02-state", "07-memory/02-state"),

    # 09-output
    ("09-output/02-archive", "09-output/02-archive"),

    # 10-support
    ("10-support/07-infrastructure", "10-support/07-infrastructure"),
    ("10-support/06-iteration", "10-support/06-iteration"),
    ("10-support/05-capabilities", "10-support/05-capabilities"),
    ("10-support/04-daemons", "10-support/04-daemons"),
    ("10-support/03-bridge", "10-support/03-bridge")
]

# 1. Update all file contents
print("Updating file contents...")
md_files = glob.glob("**/*.md", recursive=True) + glob.glob("**/*.py", recursive=True) + glob.glob("**/*.yaml", recursive=True)
for filepath in md_files:
    if "node_modules" in filepath or ".venv" in filepath or ".git" in filepath:
        continue
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        for old_path, new_path in moves:
            content = content.replace(old_path, new_path)
            
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Updated references in {filepath}")
    except Exception as e:
        print(f"Error reading {filepath}: {e}")

# 2. Move directories
print("\nMoving directories...")
for old_path, new_path in moves:
    if not os.path.exists(old_path):
        print(f"Skip: {old_path} does not exist")
        continue
        
    if os.path.exists(new_path):
        print(f"Merge: {old_path} -> {new_path}")
        # Move contents of old_path to new_path
        for item in os.listdir(old_path):
            s = os.path.join(old_path, item)
            d = os.path.join(new_path, item)
            if os.path.exists(d):
                print(f"  Warning: {d} already exists, skipping {s}")
            else:
                shutil.move(s, d)
        shutil.rmtree(old_path)
    else:
        print(f"Rename: {old_path} -> {new_path}")
        shutil.move(old_path, new_path)

print("\nDone!")
