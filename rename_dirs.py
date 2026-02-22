import os
import subprocess

# Reverse order to avoid collisions
renames = [
    ("06-context/90-archives/releases", "06-context/90-archives/releases"),
    ("06-context/90-archives/weekly", "06-context/90-archives/weekly"),
    ("06-context/30-areas/automation", "06-context/30-areas/automation"),
    ("06-context/10-inbox", "06-context/10-inbox"),
    ("06-context/30-areas/capabilities", "06-context/30-areas/capabilities"),
    ("06-context/20-projects", "06-context/20-projects"),
    ("10-support/06-iteration", "10-support/07-iteration"),
    ("10-support/06-templates", "10-support/06-templates"),
]

def run_cmd(cmd):
    print(f"Running: {cmd}")
    subprocess.run(cmd, shell=True, check=True)

# 1. Move files and remove empty/duplicate dirs
run_cmd("git mv 09-output/01-reports/* 09-output/01-reports/ 2>/dev/null || true")
run_cmd("rm -rf 09-output/01-reports")
run_cmd("rm -rf 10-support/07-infrastructure")
run_cmd("rm -rf 10-support/08-infrastructure")

# 2. Rename directories
for old, new in renames:
    if os.path.exists(old):
        run_cmd(f"git mv {old} {new}")

# 3. Update references in all files
def update_references():
    for root, dirs, files in os.walk("."):
        if ".git" in root or "node_modules" in root or "__pycache__" in root:
            continue
        for file in files:
            if file.endswith((".py", ".pyc", ".db", ".bak", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".svg", ".woff", ".woff2", ".ttf", ".eot")):
                if not file.endswith(".py"):
                    continue
            
            filepath = os.path.join(root, file)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()
                
                new_content = content
                # Also replace 09-output/01-reports with 09-output/01-reports
                new_content = new_content.replace("09-output/01-reports", "09-output/01-reports")
                
                for old, new in renames:
                    new_content = new_content.replace(old, new)
                
                if new_content != content:
                    with open(filepath, "w", encoding="utf-8") as f:
                        f.write(new_content)
                    print(f"Updated references in {filepath}")
            except Exception as e:
                pass # Skip binary files or unreadable files

update_references()
