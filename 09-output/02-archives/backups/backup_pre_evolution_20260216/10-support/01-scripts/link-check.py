import os
import re
import sys

def check_links(root_dir):
    link_pattern = re.compile(r'\[.*?\]\((.*?)\)')
    broken_links = []
    total_links = 0
    
    for dirpath, dirnames, filenames in os.walk(root_dir):
        if '.git' in dirnames:
            dirnames.remove('.git')
            
        for filename in filenames:
            if not filename.endswith('.md'):
                continue
                
            filepath = os.path.join(dirpath, filename)
            relpath = os.path.relpath(filepath, root_dir)
            
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
            except Exception as e:
                print(f"Error reading {relpath}: {e}")
                continue
                
            links = link_pattern.findall(content)
            for link in links:
                # Ignore external links
                if link.startswith('http') or link.startswith('mailto:'):
                    continue
                    
                # Ignore anchors only for now (unless we check them too, but let's focus on files)
                if link.startswith('#'):
                    continue
                
                total_links += 1
                
                # Handle anchor in path (path/to/file.md#anchor)
                target_path = link.split('#')[0]
                if not target_path: # Just anchor #foo
                    continue
                    
                # Resolve path
                if target_path.startswith('/'):
                    # Absolute path in repo? Assume relative to root for now or system absolute
                    # Usually md links are relative. If starts with /, it might be problem or absolute to root.
                    # Let's assume relative to root if starts with / (uncommon in standard md)
                    # For this check, let's treat it as broken if not found relative to file or root
                    candidate = os.path.join(root_dir, target_path.lstrip('/'))
                else:
                    candidate = os.path.join(dirpath, target_path)
                
                # Normalize
                candidate = os.path.normpath(candidate)
                
                if not os.path.exists(candidate):
                    broken_links.append({
                        'source': relpath,
                        'target': link,
                        'resolved': candidate
                    })

    return total_links, broken_links

if __name__ == "__main__":
    root = "/Users/xiamingxing/Library/Mobile Documents/com~apple~CloudDocs/SharedBrain"
    total, broken = check_links(root)
    print(f"Total internal links checked: {total}")
    print(f"Broken links found: {len(broken)}")
    if broken:
        print("\nTop 10 Broken Links:")
        for b in broken[:10]:
            print(f"- In {b['source']}: {b['target']}")
