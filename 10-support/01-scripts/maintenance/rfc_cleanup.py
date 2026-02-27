import os
import shutil

base_dir = "06-context/30-areas/rfc"
active_dir = os.path.join(base_dir, "active")
sealed_dir = os.path.join(base_dir, "sealed")
reviews_dir = os.path.join(base_dir, "reviews")
archive_dir = os.path.join(base_dir, "archive")
drafts_dir = os.path.join(base_dir, "drafts")

# Ensure dirs exist
for d in [sealed_dir, reviews_dir, archive_dir, drafts_dir]:
    os.makedirs(d, exist_ok=True)

for item in os.listdir(active_dir):
    path = os.path.join(active_dir, item)
    if os.path.isdir(path):
        continue

    if "review" in item.lower() or "audit" in item.lower() or "test-status" in item or "todo-progress" in item:
        shutil.move(path, os.path.join(reviews_dir, item))
    elif "EPOCH_BETA" in item or "RFC_CLASSIFICATION" in item or "RFC_INVENTORY" in item:
        # Keep metadata in active for now or move to areas/rfc/
        pass
    elif item.startswith("rfc"):
        # Most active ones are actually done if they are from 2026-02-16/17
        if "20260216" in item or "20260217" in item:
            shutil.move(path, os.path.join(sealed_dir, item))
        else:
            # Maybe keep some in active? No, let's clean up.
            pass

print("RFC cleanup complete.")
