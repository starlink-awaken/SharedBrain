import os, glob, yaml

moves = {
    "00-origin/.layermap.yaml": [
        ("04-identity", "05-identity"),
        ("05-blueprint", "06-blueprint"),
        ("06-values", "07-values"),
        ("07-legacy", "08-legacy")
    ],
    "04-governance/.layermap.yaml": [
        ("01-protocols", "02-protocols"),
        ("02-standards", "03-standards"),
        ("03-operations", "05-operations"),
        ("04-hive-org", "06-hive-org")
    ],
    "05-actors/.layermap.yaml": [
        ("01-roles", "01-board"),
        ("02-agents", "02-executives"),
        ("05-council", "05-council")
    ],
    "06-context/.layermap.yaml": [
        ("02-projects", "03-projects"),
        ("03-sessions", "04-sessions"),
        ("04-capability-map", "05-capability-map"),
        ("06-ingestion", "06-ingestion"),
        ("07-automation", "07-automation"),
        ("08-weekly", "08-weekly"),
        ("09-releases", "09-releases")
    ],
    "07-memory/.layermap.yaml": [
        ("02-vector", "03-vector"),
        ("03-sqlite", "04-sqlite"),
        ("04-learnings", "06-learnings"),
        ("05-audit", "09-audit"),
        ("06-archive", "12-archive")
    ],
    "09-output/.layermap.yaml": [
        ("02-archives", "02-archive")
    ],
    "10-support/.layermap.yaml": [
        ("02-bridge", "03-bridge"),
        ("04-capabilities", "05-capabilities"),
        ("05-iteration", "06-iteration"),
        ("08-infrastructure", "07-infrastructure")
    ]
}

for filepath, replacements in moves.items():
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            content = f.read()
        for old, new in replacements:
            content = content.replace(old, new)
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"Fixed {filepath}")

