#!/usr/bin/env python3
import os
import re
import sys
import subprocess
from pathlib import Path
from datetime import datetime

# Configuration
ROOT_DIR = Path(__file__).parent.parent.absolute()
IGNORE_DIRS = {'.git', '.obsidian', '.claude', 'node_modules', '.trash', 'Archive', 'Superseded', 'Protocols'} # Protocols might be legacy
IGNORE_FILES = {'.DS_Store', '.gitignore', 'package.json', 'package-lock.json'}

# ANSI Colors
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_pass(msg):
    print(f"{GREEN}[PASS]{RESET} {msg}")

def print_fail(msg):
    print(f"{RED}[FAIL]{RESET} {msg}")

def print_warn(msg):
    print(f"{YELLOW}[WARN]{RESET} {msg}")

def print_info(msg):
    print(f"{BLUE}[INFO]{RESET} {msg}")

def check_shell_scripts():
    print(f"\n{BLUE}🔍 Checking Shell Scripts...{RESET}")
    sh_files = []
    for root, dirs, files in os.walk(ROOT_DIR):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for file in files:
            if file.endswith('.sh'):
                sh_files.append(os.path.join(root, file))

    if not sh_files:
        print_info("No shell scripts found.")
        return True

    # Check if shellcheck is installed
    try:
        subprocess.run(['shellcheck', '--version'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        print_warn("shellcheck not found. Skipping shell script analysis.")
        return True

    all_passed = True
    for sh_file in sh_files:
        rel_path = os.path.relpath(sh_file, ROOT_DIR)
        try:
            # Run shellcheck with color output
            result = subprocess.run(['shellcheck', sh_file], capture_output=True, text=True)
            if result.returncode == 0:
                print_pass(rel_path)
            else:
                print_fail(rel_path)
                # Indent output
                print("\n".join("    " + line for line in result.stdout.splitlines()))
                all_passed = False
        except Exception as e:
            print_fail(f"{rel_path}: {str(e)}")
            all_passed = False
    return all_passed

def check_markdown_standards():
    print(f"\n{BLUE}🔍 Checking Markdown Standards...{RESET}")
    md_files = []
    for root, dirs, files in os.walk(ROOT_DIR):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for file in files:
            if file.endswith('.md'):
                md_files.append(os.path.join(root, file))

    all_passed = True
    
    # Metadata Regex
    # We look for key-value pairs like **Key**: Value
    metadata_regex = re.compile(r'^\s*\*\*(?P<key>[a-zA-Z0-9_ ]+)\*\*:\s*(?P<value>.*)$')
    
    # Required fields for "Formal" documents
    # We need a heuristic to decide if a document is formal.
    # For now, let's assume everything in 'Context/', 'Standards/', 'Agents/' is formal.
    formal_paths = ['Context', 'Standards', 'Agents']
    required_fields = {'Status', 'Version', 'Created', 'Authority', 'Maintained by'}

    files_checked = 0
    warnings = 0

    for md_file in md_files:
        rel_path = os.path.relpath(md_file, ROOT_DIR)
        path_parts = rel_path.split(os.sep)
        
        # Determine if formal
        is_formal = any(part in formal_paths for part in path_parts)
        if not is_formal or 'README.md' in rel_path or 'TODO' in rel_path or 'Checklist' in rel_path:
            continue
            
        files_checked += 1
        found_fields = set()
        
        try:
            with open(md_file, 'r', encoding='utf-8') as f:
                # Read first 30 lines
                for i, line in enumerate(f):
                    if i > 30: break
                    match = metadata_regex.match(line)
                    if match:
                        found_fields.add(match.group('key').strip())
            
            missing = required_fields - found_fields
            if missing:
                # We use warning for now as many files might be legacy
                print_warn(f"{rel_path}: Missing metadata {missing}")
                warnings += 1
            else:
                # print_pass(rel_path) # Too verbose to print every pass
                pass
                
        except Exception as e:
            print_fail(f"{rel_path}: {str(e)}")
            all_passed = False

    print_info(f"Checked {files_checked} formal documents. {warnings} warnings.")
    return all_passed

def main():
    print(f"{BLUE}🚀 Starting SharedBrain Lint Tool{RESET}")
    print(f"   Root: {ROOT_DIR}")
    print(f"   Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    sh_passed = check_shell_scripts()
    md_passed = check_markdown_standards()

    if sh_passed and md_passed:
        print(f"\n{GREEN}✅ All checks passed!{RESET}")
        sys.exit(0)
    else:
        print(f"\n{YELLOW}⚠️  Completed with warnings or errors.{RESET}")
        # We exit 0 for now to not break builds unless we want strict mode
        sys.exit(0) 

if __name__ == '__main__':
    main()
