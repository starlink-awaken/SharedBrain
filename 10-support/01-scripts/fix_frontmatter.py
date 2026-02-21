#!/usr/bin/env python3
import os
import re
import datetime
import yaml

EXCLUDE_DIRS = ['02-heaven', '.git', 'node_modules', '__pycache__', 'venv', '.venv', '99-backup', '.brain', '.github']
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))

MAPPING = {
    '00-origin': {'Type': 'Identity', 'Layer': 'L-2', 'Owner': '@Prime'},
    '01-philosophy': {'Type': 'Philosophy', 'Layer': 'L-1', 'Owner': '@Prime'},
    '03-vision': {'Type': 'Vision', 'Layer': 'L1', 'Owner': '@Prime'},
    '04-governance': {'Type': 'Standard', 'Layer': 'L2', 'Owner': '@Prime'},
    '05-actors': {'Type': 'Profile', 'Layer': 'L3', 'Owner': '@Prime'},
    '06-context': {'Type': 'Context', 'Layer': 'L3', 'Owner': '@Worker'},
    '07-memory': {'Type': 'Memory', 'Layer': 'L4', 'Owner': '@Worker'},
    '08-infrastructure': {'Type': 'System', 'Layer': 'L4', 'Owner': '@Worker'},
    '09-output': {'Type': 'Report', 'Layer': 'L4', 'Owner': '@Worker'},
    '10-support': {'Type': 'Support', 'Layer': 'L4', 'Owner': '@Worker'},
}

STATUS_NORMALIZATION = {
    'COMPLETED': 'ARCHIVED',
    'COMPLETE': 'ARCHIVED',
    'RESEARCH': 'WIP',
    'FINAL': 'ARCHIVED',
    'APPROVED': 'ACTIVE',
    'DONE': 'ARCHIVED',
    'RESOLVED': 'ARCHIVED',
    'CLOSED': 'ARCHIVED',
    'PROPOSED': 'DRAFT',
    'PROPOSAL': 'DRAFT',
    'IN_PROGRESS': 'WIP',
    'IN PROGRESS': 'WIP',
    'PENDING': 'WIP',
    'IMPLEMENTED': 'ACTIVE',
    'MERGED': 'ARCHIVED',
    'REJECTED': 'ARCHIVED',
    'OBSOLETE': 'DEPRECATED',
    'ABANDONED': 'ARCHIVED',
    'DRAFTING': 'DRAFT',
    'REVIEW': 'WIP',
    'DRAFT ': 'DRAFT',
    'ACTIVE ': 'ACTIVE',
    'ACTIVE': 'ACTIVE',
    'AUDIT_CRITICAL': 'WIP',
    'RELEASED': 'ACTIVE',
    'CONSOLIDATED MULTI-ROLE REVIEW': 'WIP',
    'REQUIRED FOR RFC-013 APPROVAL': 'WIP',
}

LAYER_NORMALIZATION = {
    'L4 (Output)': 'L4',
    'L3 (Context)': 'L3',
    'L3-Operations': 'L3',
    'L2 (Governance)': 'L2',
    'L1 (Vision)': 'L1',
    'L0 (Heaven)': 'L0',
    'L-1 (Philosophy)': 'L-1',
    'L-2 (Origin)': 'L-2',
}

REQUIRED_FIELDS = ['Type', 'Status', 'Version', 'Owner', 'Created', 'Layer']
DEFAULT_STATUS = 'ACTIVE'
DEFAULT_VERSION = '1.0'

def get_defaults_for_path(filepath):
    rel_path = os.path.relpath(filepath, ROOT_DIR)
    for prefix, defaults in MAPPING.items():
        if rel_path.startswith(prefix):
            return defaults
    return {'Type': 'Document', 'Layer': 'Unknown', 'Owner': '@Worker'}

def process_file(filepath, dry_run=True):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    match = re.match(r'^---\n(.*?)\n---\n(.*)', content, re.DOTALL)
    
    if match:
        frontmatter_str = match.group(1)
        body = match.group(2)
        try:
            data = yaml.safe_load(frontmatter_str) or {}
        except yaml.YAMLError:
            print(f"Error parsing YAML in {filepath}")
            return False
    else:
        data = {}
        body = content
        frontmatter_str = ""

    defaults = get_defaults_for_path(filepath)
    modified = False

    if 'Type' not in data:
        data['Type'] = defaults['Type']
        modified = True
    if 'Status' not in data:
        data['Status'] = DEFAULT_STATUS
        modified = True
    if 'Version' not in data:
        data['Version'] = DEFAULT_VERSION
        modified = True
    if 'Owner' not in data:
        data['Owner'] = defaults['Owner']
        modified = True
    if 'Created' not in data:
        data['Created'] = datetime.datetime.now().strftime('%Y-%m-%d')
        modified = True
    if 'Layer' not in data:
        data['Layer'] = defaults['Layer']
        modified = True

    # Normalize Status
    if 'Status' in data and isinstance(data['Status'], str):
        status_upper = data['Status'].upper().strip()
        if status_upper in STATUS_NORMALIZATION:
            data['Status'] = STATUS_NORMALIZATION[status_upper]
            modified = True
            
    # Normalize Layer
    if 'Layer' in data and isinstance(data['Layer'], str):
        layer_strip = data['Layer'].strip()
        if layer_strip in LAYER_NORMALIZATION:
            data['Layer'] = LAYER_NORMALIZATION[layer_strip]
            modified = True

    new_frontmatter = yaml.dump(data, sort_keys=False, default_flow_style=False)
    if new_frontmatter.strip() != frontmatter_str.strip():
        modified = True

    if modified:
        new_content = f"---\n{new_frontmatter}---\n{body}"
        
        if not dry_run:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
        return True
    
    return False

def main(dry_run=True):
    modified_count = 0
    scanned_count = 0
    
    for root, dirs, files in os.walk(ROOT_DIR):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        
        for file in files:
            if file.endswith('.md'):
                filepath = os.path.join(root, file)
                scanned_count += 1
                if process_file(filepath, dry_run):
                    modified_count += 1
                    if dry_run:
                        print(f"[DRY-RUN] Would modify: {os.path.relpath(filepath, ROOT_DIR)}")
                    else:
                        print(f"Modified: {os.path.relpath(filepath, ROOT_DIR)}")
                        
    print(f"\nScanned {scanned_count} files.")
    print(f"{'Would modify' if dry_run else 'Modified'} {modified_count} files.")

if __name__ == '__main__':
    import sys
    dry_run = '--execute' not in sys.argv
    main(dry_run)
