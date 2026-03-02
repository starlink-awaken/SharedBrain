
with open('bin/bos_cli/main.py') as f:
    content = f.read()

# Fix the import path for the Orchestrator
content = content.replace(
    'from agent_orchestrator import ArterialOrchestrator',
    'import sys\n        import os\n        sys.path.insert(0, os.path.join(project_root, "nucleus", "Z-Microkernel", "organs"))\n        from agent_orchestrator import ArterialOrchestrator'
)

with open('bin/bos_cli/main.py', 'w') as f:
    f.write(content)
