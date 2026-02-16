#!/usr/bin/env python3
import os
import re
import yaml
import logging
from typing import Dict, List, Optional, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Required keys for the new metadata standard
REQUIRED_KEYS: List[str] = ["Status", "Version", "Owner", "Authority"]

# Default values if keys cannot be inferred
DEFAULTS: Dict[str, str] = {
    "Status": "ACTIVE",
    "Version": "1.0",
    "Owner": "@Avatar",
    "Authority": "01-philosophy/01-constitution/philosophy-constitution.md"
}

# Authority Inference Map based on directory
AUTHORITY_MAP: Dict[str, str] = {
    "01-philosophy": "@Prime",
    "02-heaven": "01-philosophy/01-constitution/philosophy-constitution.md",
    "03-vision": "02-heaven/INDEX.md",
    "04-governance": "02-heaven/INDEX.md",
    "05-actors": "04-governance/INDEX.md",
    "06-context": "04-governance/INDEX.md",
    "07-memory": "04-governance/INDEX.md",
    "08-infrastructure": "04-governance/INDEX.md",
    "09-support": "04-governance/INDEX.md",
    "10-support": "04-governance/INDEX.md",
}

def infer_owner(filepath: str) -> str:
    """Infers owner based on path and filename.
    
    Args:
        filepath: Path to the file
        
    Returns:
        Inferred owner string (e.g., '@Prime', '@Board')
    """
    if "@worker-" in filepath.lower():
        match = re.search(r'@worker-([a-z0-9-]+)', filepath.lower())
        if match:
            return f"@{match.group(1).capitalize()}"
    if "05-actors" in filepath:
        return "@Board"
    if "01-philosophy" in filepath or "02-heaven" in filepath:
        return "@Prime"
    return "@Avatar"

def infer_authority(filepath: str) -> str:
    """Infers authority based on path.
    
    Args:
        filepath: Path to the file
        
    Returns:
        Inferred authority reference path
    """
    for path_prefix, authority in AUTHORITY_MAP.items():
        if filepath.startswith(path_prefix):
            return authority
    return DEFAULTS["Authority"]

def process_file(filepath: str) -> None:
    """Process a file to fix metadata.
    
    Args:
        filepath: Path to the file to process
        
    Returns:
        None
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        logger.error(f"File not found: {filepath}")
        return
    except PermissionError:
        logger.error(f"Permission denied reading: {filepath}")
        return
    except UnicodeDecodeError as e:
        logger.error(f"Encoding error in {filepath}: {e}")
        return
    except Exception as e:
        logger.error(f"Unexpected error reading {filepath}: {e}")
        return

    # 1. Extract existing Frontmatter
    frontmatter = {}
    frontmatter_raw = ""
    has_frontmatter = False
    
    frontmatter_match = re.search(r'^---\s*\n(.*?)\n---', content, re.MULTILINE | re.DOTALL)
    if frontmatter_match:
        has_frontmatter = True
        frontmatter_raw = frontmatter_match.group(0)
        fm_text = frontmatter_match.group(1)
        # Pre-process to quote unquoted values starting with @
        fm_text_fixed = re.sub(r':\s*(@[a-zA-Z0-9-]+)\s*$', r': "\1"', fm_text, flags=re.MULTILINE)
        try:
            frontmatter = yaml.safe_load(fm_text_fixed) or {}
        except yaml.YAMLError as e:
            # Fallback for very broken YAML: try regex extraction
            logger.warning(f"YAML parse failed for {filepath}: {e}. Falling back to regex.")
            fallback_meta = {}
            for line in fm_text.split('\n'):
                m = re.match(r'^\s*([a-zA-Z0-9_-]+)\s*:\s*(.*)', line)
                if m:
                    fallback_meta[m.group(1)] = m.group(2).strip().strip('"').strip("'")
            frontmatter = fallback_meta

    # 2. Extract standard **Key**: Value metadata from the rest of the content
    content_without_fm = content
    if has_frontmatter:
        content_without_fm = content.replace(frontmatter_raw, "", 1).strip()
    
    standard_metadata = {}
    standard_pattern = r'\*\*([a-zA-Z0-9_-]+)\*\*:\s*(.*)'
    matches = list(re.finditer(standard_pattern, content_without_fm))
    
    for match in matches:
        key = match.group(1)
        value = match.group(2).strip()
        # Only take it if it's one of the keys we care about or if we have nothing better
        if key in REQUIRED_KEYS or key not in frontmatter:
            standard_metadata[key] = value

    # 3. Merge Metadata
    # We want to keep information from both. 
    # Frontmatter takes priority for duplicate keys, but we take all unique keys.
    merged_meta = {**standard_metadata, **frontmatter}
    
    # 4. Fill Missing Keys
    changed = False
    if "Status" not in merged_meta:
        merged_meta["Status"] = DEFAULTS["Status"]
        changed = True
    if "Version" not in merged_meta:
        merged_meta["Version"] = DEFAULTS["Version"]
        changed = True
    if "Owner" not in merged_meta:
        merged_meta["Owner"] = infer_owner(filepath)
        changed = True
    if "Authority" not in merged_meta:
        merged_meta["Authority"] = infer_authority(filepath)
        changed = True

    # If we found standard metadata in the body, we MUST clean it up and update FM
    if standard_metadata:
        changed = True

    if not has_frontmatter:
        changed = True

    if not changed:
        return False # Truly no changes found

    # 5. Construct New Frontmatter
    # Use yaml.safe_dump to ensure special characters like '@' are quoted correctly
    # Filter out empty or None values
    clean_meta = {k: v for k, v in merged_meta.items() if v is not None}
    
    # We want to preserve the order of REQUIRED_KEYS
    ordered_meta = {}
    for key in REQUIRED_KEYS:
        if key in clean_meta:
            ordered_meta[key] = clean_meta[key]
    for key, val in clean_meta.items():
        if key not in REQUIRED_KEYS:
            ordered_meta[key] = val

    new_fm_content = yaml.dump(ordered_meta, sort_keys=False, allow_unicode=True).strip()
    new_fm_block = f"---\n{new_fm_content}\n---\n"

    # 6. Reconstruct Content
    # We want to remove the old FM and potentially the old **Key**: Value lines IF they were mapped
    new_content = content
    if has_frontmatter:
        new_content = new_content.replace(frontmatter_raw, "", 1).strip()
    
    # Clean up standard metadata lines if they are at the top (typical for SharedBrain)
    # This is a bit risky, let's only do it if they appear before any major header or if they were matched
    lines = new_content.split('\n')
    cleaned_lines = []
    removed_meta = False
    for line in lines:
        if re.match(standard_pattern, line):
            # If the key in the line is now in our FM, we can safely remove it from the body
            match = re.search(standard_pattern, line)
            key = match.group(1)
            if key in merged_meta:
                removed_meta = True
                continue
        cleaned_lines.append(line)
    
    final_body = "\n".join(cleaned_lines).strip()
    final_content = new_fm_block + "\n" + final_body + "\n"

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(final_content)
    
    return True

def main():
    root_dir = "."
    fixed_count = 0
    total_count = 0
    
    exclude_dirs = [".git", ".agent", "node_modules", ".beads", "tmp", "10-support/01-scripts"]

    for root, dirs, files in os.walk(root_dir):
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        for file in files:
            if file.endswith(".md"):
                total_count += 1
                filepath = os.path.relpath(os.path.join(root, file), root_dir)
                try:
                    if process_file(filepath):
                        print(f"✅ Fixed: {filepath}")
                        fixed_count += 1
                except Exception as e:
                    print(f"❌ Error processing {filepath}: {e}")

    print("-" * 50)
    print(f"📊 Processed {total_count} files.")
    print(f"🛠️  Fixed/Updated {fixed_count} files.")

if __name__ == "__main__":
    main()
