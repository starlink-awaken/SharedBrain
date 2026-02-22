import os
import shutil
from datetime import datetime

class PARAGardener:
    """
    Automates the PARA refactor for 06-context.
    States: 10-inbox, 20-projects, 30-areas, 40-resources, 90-archives
    """
    
    def __init__(self, root_dir: str = "06-context"):
        self.root = root_dir
        self.dirs = ["10-inbox", "20-projects", "30-areas", "40-resources", "90-archives"]

    def setup_structure(self):
        for d in self.dirs:
            path = os.path.join(self.root, d)
            if not os.path.exists(path):
                os.makedirs(path)
                print(f"Created PARA directory: {path}")

    def archive_stale_files(self, days: int = 30):
        """Move files not modified in X days to archives."""
        # This is a safe dry-run prototype
        projects_dir = os.path.join(self.root, "20-projects")
        if not os.path.exists(projects_dir): return
        
        for item in os.listdir(projects_dir):
            path = os.path.join(projects_dir, item)
            mtime = os.path.getmtime(path)
            age = (datetime.now().timestamp() - mtime) / 86400
            
            if age > days:
                print(f"Dry-Run: Would move {item} to 90-archives (Age: {age:.1f} days)")

    def migrate_existing(self):
        """Map existing SharedBrain directories to PARA structure."""
        mapping = {
            "03-projects": "20-projects",
            "05-plans": "20-projects",
            "04-sessions": "10-inbox",
            "07-ingestion": "10-inbox",
            "01-rfc": "30-areas/rfc",
            "02-todos": "20-projects/todos",
            "06-capability-map": "30-areas/capabilities",
            "08-automation": "30-areas/automation",
            "09-weekly": "90-archives/weekly",
            "10-releases": "90-archives/releases",
            "RFC_Active": "20-projects/rfc_active"
        }
        
        for old, new in mapping.items():
            old_path = os.path.join(self.root, old)
            new_path = os.path.join(self.root, new)
            
            if os.path.exists(old_path):
                # Ensure parent exists
                os.makedirs(os.path.dirname(new_path), exist_ok=True)
                
                # Check if new path already exists
                if os.path.exists(new_path):
                    # Move contents instead
                    for item in os.listdir(old_path):
                        s = os.path.join(old_path, item)
                        d = os.path.join(new_path, item)
                        if not os.path.exists(d):
                            shutil.move(s, d)
                    print(f"Merged {old} -> {new}")
                else:
                    shutil.move(old_path, new_path)
                    print(f"Migrated {old} -> {new}")

if __name__ == "__main__":
    gardener = PARAGardener()
    gardener.setup_structure()
    gardener.migrate_existing()
    gardener.archive_stale_files()
