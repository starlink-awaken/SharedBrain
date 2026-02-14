import re

content = """## 0. 设计哲学

### 核心公理"""

keywords = ['定义', 'Definition', '设计哲学']

print(f"Content snippet: {content!r}")

for kw in keywords:
    pattern = fr'(?:#{1,6}|\*\*)\s*(?:\d+\.?\s*)?{re.escape(kw)}'
    print(f"Testing pattern: {pattern} against keyword: {kw}")
    match = re.search(pattern, content, re.IGNORECASE)
    if match:
        print(f"MATCH FOUND for {kw}: {match.group(0)}")
    else:
        print(f"NO MATCH for {kw}")
