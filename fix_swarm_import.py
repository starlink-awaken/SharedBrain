
with open('bin/bos_daemon/main.py') as f:
    content = f.read()

# Fix the import path for the standby module inside main.py
content = content.replace(
    'from bin.bos_daemon.swarm_standby import start_swarm_standby_workers',
    'import sys\n        import os\n        sys.path.insert(0, os.path.dirname(__file__))\n        from swarm_standby import start_swarm_standby_workers'
)

with open('bin/bos_daemon/main.py', 'w') as f:
    f.write(content)
