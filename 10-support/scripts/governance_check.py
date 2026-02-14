import os
import re
import sys

def read_file_content(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return None

def parse_metadata(content):
    """Parses key-value pairs from the top of the markdown file."""
    metadata = {}
    lines = content.split('\n')
    for line in lines[:20]:  # Check first 20 lines
        match = re.match(r'\*\*([a-zA-Z0-9_]+)\*\*:\s*(.+)', line)
        if match:
            key = match.group(1).strip()
            value = match.group(2).strip()
            metadata[key] = value
        else:
            # Try to match simple Key: Value if ** is missing (loose mode)
            match_loose = re.match(r'([a-zA-Z0-9_]+):\s*(.+)', line)
            if match_loose and not line.startswith('-'): # Avoid list items
                 key = match_loose.group(1).strip()
                 value = match_loose.group(2).strip()
                 metadata[key] = value
    return metadata

def parse_contract_rules(contract_path):
    """Extracts validation rules from a _contract.md file."""
    rules = []
    content = read_file_content(contract_path)
    if not content:
        return rules

    # Look for "Must include" or "必须包含" section
    section_match = re.search(r'(?:Content Structure|内容结构)([\s\S]+?)(?:##|$)', content, re.IGNORECASE)
    if section_match:
        section_content = section_match.group(1)
        # Match lines like: - **Keyword (Alias1, Alias2)**: Description
        matches = re.finditer(r'-\s*\*\*([^\*]+)\*\*', section_content)
        for match in matches:
            raw_keyword = match.group(1)
            # Split by '(', '（', or just use the raw string to find aliases
            # Example: "定义 (Definition, Design Philosophy)"
            
            # Normalize brackets
            clean_keyword = raw_keyword.replace('（', '(').replace('）', ')')
            
            main_keyword = clean_keyword.split('(')[0].strip()
            aliases = [main_keyword]
            
            if '(' in clean_keyword:
                alias_part = clean_keyword.split('(')[1].strip(')')
                # Split aliases by comma or 'or'/'或'
                parts = re.split(r'[,，\s]+(?:or|或)?[\s]*', alias_part)
                aliases.extend([p.strip() for p in parts if p.strip()])
            
            rules.append({
                "type": "section_check",
                "keywords": aliases, # List of valid keywords
                "raw": match.group(0)
            })
            
    return rules

def check_file_compliance(filepath, rules):
    """Checks a single file against the rules."""
    errors = []
    content = read_file_content(filepath)
    if not content:
        return ["Unable to read file"]

    # 1. Check Metadata presence (Basic check)
    metadata = parse_metadata(content)
    if not metadata:
        errors.append("Missing Metadata (Status, Version, etc.)")

    # 2. Check Contract Rules
    for rule in rules:
        if rule["type"] == "section_check":
            keywords = rule["keywords"]
            found = False
            # Debug: print what we are looking for in GovernanceOps.md
            if "GovernanceOps.md" in filepath and "设计哲学" in keywords:
                print(f"DEBUG: Checking {filepath} for {keywords}")
                print(f"DEBUG: First 500 chars: {content[:500]!r}")

            # Check if ANY of the keywords exist as a header
            for kw in keywords:
                # Match headers like "## Definition" or "### 1. Definition" or "**Definition**"
                # (?:#{1,6}|\*\*) : Match 1-6 '#' OR '**'
                # \s* : Optional whitespace
                # (?:[\d\.]+\s*)? : Optional numbering like "1. ", "1.2 ", "1.2.3 "
                # NOTE: Double braces {{ }} are needed for f-string literal braces
                pattern = fr'(?:#{{1,6}}|\*\*)\s*(?:[\d\.]+\s*)?{re.escape(kw)}'
                
                if re.search(pattern, content, re.IGNORECASE):
                    found = True
                    if "GovernanceOps.md" in filepath and "设计哲学" in keywords:
                        print(f"DEBUG: FOUND {kw}")
                    break
            
            if not found:
                errors.append(f"Missing required section: {keywords[0]} (or aliases: {', '.join(keywords[1:])})")

    return errors

def check_directory(root_path):
    total_errors = 0
    total_files = 0
    
    # Define directories to check and their contract paths
    targets = {
        "Standards": os.path.join(root_path, "Standards"),
        "Protocols": os.path.join(root_path, "Protocols"),
        "L0": os.path.join(root_path, "L0")
    }

    for dir_name, dir_path in targets.items():
        if not os.path.exists(dir_path):
            print(f"⚠️  Directory missing: {dir_name}")
            continue

        contract_path = os.path.join(dir_path, "_contract.md")
        if not os.path.exists(contract_path):
            print(f"❌ Contract missing in {dir_name}")
            total_errors += 1
            continue
        
        print(f"🔍 Scanning {dir_name} using contract: {contract_path}...")
        rules = parse_contract_rules(contract_path)
        
        for filename in os.listdir(dir_path):
            if filename.startswith("_") or not filename.endswith(".md"):
                continue # Skip contract itself and non-md files
            
            # Skip README.md as it's usually an index, not a normative document
            if filename.lower() == "readme.md":
                continue
            
            filepath = os.path.join(dir_path, filename)
            total_files += 1
            errors = check_file_compliance(filepath, rules)
            
            if errors:
                print(f"  ❌ {filename}:")
                for err in errors:
                    print(f"     - {err}")
                total_errors += 1
            else:
                print(f"  ✅ {filename}")

    return total_errors, total_files

if __name__ == "__main__":
    root = os.getcwd()
    print("🚀 老王治理脚本 (Governance Check v1.1) 启动...")
    print(f"📂 根目录: {root}")
    print("-" * 50)
    
    total_errors, total_files = check_directory(root)
    
    print("-" * 50)
    print(f"📊 扫描完成: 检查了 {total_files} 个文件")
    if total_errors > 0:
        print(f"💥 发现 {total_errors} 个违规文件！赶紧去修，别等着过年！")
        sys.exit(1)
    else:
        print("✨ 完美。虽然我不信会有完美的代码，但这次算你过关。")
        sys.exit(0)
