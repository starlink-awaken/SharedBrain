---
Type: Markdown
Status: Active
Authority: nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md
---

# Hardcoded Path Scan Report

Found 271 issue(s)

## ERROR (13)

### Z-Microkernel/organs/compute_harvester.py:24
```python
self.cc_switch_db = "/Users/xiamingxing/Library/Mobile Documents/com~apple~CloudDocs/SharedConf/CC_Switch/cc-switch.db"
```
**Path**: `/Users/xiamingxing/Library/Mobile Documents/com~apple~CloudDocs/SharedConf/CC_Switch/cc-switch.db`

### Z-Microkernel/organs/compute_harvester.py:25
```python
self.antigravity_cfg = "/Users/xiamingxing/.antigravity_tools/accounts.json"
```
**Path**: `/Users/xiamingxing/.antigravity_tools/accounts.json`

### Z-Microkernel/organs/leviathan_dashboard.py:8
```python
def __init__(self, root_dir='/Volumes/Model/Workspace/SharedBrain'):
```
**Path**: `/Volumes/Model/Workspace/SharedBrain`

### Z-Microkernel/organs/primordial_toolkit.py:33
```python
self.root = Path(root_dir or os.environ.get("BOS_ROOT", "/Volumes/Model/Workspace/SharedBrain"))
```
**Path**: `/Volumes/Model/Workspace/SharedBrain`

### Z-Microkernel/organs/env_resolver.py:30
```python
self.root = Path(os.environ.get("BOS_ROOT", "/Volumes/Model/Workspace/SharedBrain"))
```
**Path**: `/Volumes/Model/Workspace/SharedBrain`

### Z-Microkernel/organs/archetype_distiller.py:24
```python
self.root = Path(root_dir or os.environ.get("BOS_ROOT", "/Volumes/Model/Workspace/SharedBrain"))
```
**Path**: `/Volumes/Model/Workspace/SharedBrain`

### Z-Spore/engine/compute_harvester.py:24
```python
self.cc_switch_db = "/Users/xiamingxing/Library/Mobile Documents/com~apple~CloudDocs/SharedConf/CC_Switch/cc-switch.db"
```
**Path**: `/Users/xiamingxing/Library/Mobile Documents/com~apple~CloudDocs/SharedConf/CC_Switch/cc-switch.db`

### Z-Spore/engine/compute_harvester.py:25
```python
self.antigravity_cfg = "/Users/xiamingxing/.antigravity_tools/accounts.json"
```
**Path**: `/Users/xiamingxing/.antigravity_tools/accounts.json`

### Z-Spore/engine/leviathan_dashboard.py:8
```python
def __init__(self, root_dir='/Volumes/Model/Workspace/SharedBrain'):
```
**Path**: `/Volumes/Model/Workspace/SharedBrain`

### Z-Spore/engine/primordial_toolkit.py:33
```python
self.root = Path(root_dir or os.environ.get("BOS_ROOT", "/Volumes/Model/Workspace/SharedBrain"))
```
**Path**: `/Volumes/Model/Workspace/SharedBrain`

### Z-Spore/engine/mutation_validator.py:23
```python
self.root = Path(root_dir or os.environ.get("BOS_ROOT", "/Volumes/Model/Workspace/SharedBrain"))
```
**Path**: `/Volumes/Model/Workspace/SharedBrain`

### Z-Spore/engine/env_resolver.py:30
```python
self.root = Path(os.environ.get("BOS_ROOT", "/Volumes/Model/Workspace/SharedBrain"))
```
**Path**: `/Volumes/Model/Workspace/SharedBrain`

### Z-Spore/engine/archetype_distiller.py:24
```python
self.root = Path(root_dir or os.environ.get("BOS_ROOT", "/Volumes/Model/Workspace/SharedBrain"))
```
**Path**: `/Volumes/Model/Workspace/SharedBrain`

## WARNING (258)

### Z-Spore/bootstrap.py:11
```python
SPORE_ROOT = WORKSPACE / "nucleus/Z-Spore"
```
**Path**: `nucleus/Z-Spore`

### Z-Spore/bootstrap.py:21
```python
("init/bootloader.py", "nucleus/Z-Microkernel/organs/bootloader.py"),
```
**Path**: `init/bootloader.py`

### Z-Spore/bootstrap.py:21
```python
("init/bootloader.py", "nucleus/Z-Microkernel/organs/bootloader.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/bootloader.py`

### Z-Spore/bootstrap.py:22
```python
("engine/env_resolver.py", "nucleus/Z-Microkernel/organs/env_resolver.py"),
```
**Path**: `engine/env_resolver.py`

### Z-Spore/bootstrap.py:22
```python
("engine/env_resolver.py", "nucleus/Z-Microkernel/organs/env_resolver.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/env_resolver.py`

### Z-Spore/bootstrap.py:23
```python
("engine/llm_adapter.py", "nucleus/Z-Microkernel/organs/llm_adapter.py"),
```
**Path**: `engine/llm_adapter.py`

### Z-Spore/bootstrap.py:23
```python
("engine/llm_adapter.py", "nucleus/Z-Microkernel/organs/llm_adapter.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/llm_adapter.py`

### Z-Spore/bootstrap.py:24
```python
("init/base_membrane.py", "nucleus/Z-Microkernel/organs/base_membrane.py"),
```
**Path**: `init/base_membrane.py`

### Z-Spore/bootstrap.py:24
```python
("init/base_membrane.py", "nucleus/Z-Microkernel/organs/base_membrane.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/base_membrane.py`

### Z-Spore/bootstrap.py:25
```python
("engine/cognitive_bus.py", "nucleus/Z-Microkernel/organs/cognitive_bus.py"),
```
**Path**: `engine/cognitive_bus.py`

### Z-Spore/bootstrap.py:25
```python
("engine/cognitive_bus.py", "nucleus/Z-Microkernel/organs/cognitive_bus.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/cognitive_bus.py`

### Z-Spore/bootstrap.py:26
```python
("engine/archetype_distiller.py", "nucleus/Z-Microkernel/organs/archetype_distiller.py"),
```
**Path**: `engine/archetype_distiller.py`

### Z-Spore/bootstrap.py:26
```python
("engine/archetype_distiller.py", "nucleus/Z-Microkernel/organs/archetype_distiller.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/archetype_distiller.py`

### Z-Spore/bootstrap.py:27
```python
("engine/membrane_gateway.py", "nucleus/Z-Microkernel/organs/membrane_gateway.py"),
```
**Path**: `engine/membrane_gateway.py`

### Z-Spore/bootstrap.py:27
```python
("engine/membrane_gateway.py", "nucleus/Z-Microkernel/organs/membrane_gateway.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/membrane_gateway.py`

### Z-Spore/bootstrap.py:28
```python
("engine/capability_registry.py", "nucleus/Z-Microkernel/organs/capability_registry.py"),
```
**Path**: `engine/capability_registry.py`

### Z-Spore/bootstrap.py:28
```python
("engine/capability_registry.py", "nucleus/Z-Microkernel/organs/capability_registry.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/capability_registry.py`

### Z-Spore/bootstrap.py:29
```python
("engine/a2a_protocol.py", "nucleus/Z-Microkernel/organs/a2a_protocol.py"),
```
**Path**: `engine/a2a_protocol.py`

### Z-Spore/bootstrap.py:29
```python
("engine/a2a_protocol.py", "nucleus/Z-Microkernel/organs/a2a_protocol.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/a2a_protocol.py`

### Z-Spore/bootstrap.py:30
```python
("engine/synapse_hub.py", "nucleus/Z-Microkernel/organs/synapse_hub.py"),
```
**Path**: `engine/synapse_hub.py`

### Z-Spore/bootstrap.py:30
```python
("engine/synapse_hub.py", "nucleus/Z-Microkernel/organs/synapse_hub.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/synapse_hub.py`

### Z-Spore/bootstrap.py:31
```python
("engine/cognitive_gateway.py", "nucleus/Z-Microkernel/organs/cognitive_gateway.py"),
```
**Path**: `engine/cognitive_gateway.py`

### Z-Spore/bootstrap.py:31
```python
("engine/cognitive_gateway.py", "nucleus/Z-Microkernel/organs/cognitive_gateway.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/cognitive_gateway.py`

### Z-Spore/bootstrap.py:32
```python
("engine/refinement_daemon.py", "nucleus/Z-Microkernel/organs/refinement_daemon.py"),
```
**Path**: `engine/refinement_daemon.py`

### Z-Spore/bootstrap.py:32
```python
("engine/refinement_daemon.py", "nucleus/Z-Microkernel/organs/refinement_daemon.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/refinement_daemon.py`

### Z-Spore/bootstrap.py:33
```python
("engine/agent_daemon_base.py", "nucleus/Z-Microkernel/organs/agent_daemon_base.py"),
```
**Path**: `engine/agent_daemon_base.py`

### Z-Spore/bootstrap.py:33
```python
("engine/agent_daemon_base.py", "nucleus/Z-Microkernel/organs/agent_daemon_base.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/agent_daemon_base.py`

### Z-Spore/bootstrap.py:34
```python
("engine/claude_worker.py", "nucleus/Z-Microkernel/organs/claude_worker.py"),
```
**Path**: `engine/claude_worker.py`

### Z-Spore/bootstrap.py:34
```python
("engine/claude_worker.py", "nucleus/Z-Microkernel/organs/claude_worker.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/claude_worker.py`

### Z-Spore/bootstrap.py:35
```python
("engine/kiro_adapter.py", "nucleus/Z-Microkernel/organs/kiro_adapter.py"),
```
**Path**: `engine/kiro_adapter.py`

### Z-Spore/bootstrap.py:35
```python
("engine/kiro_adapter.py", "nucleus/Z-Microkernel/organs/kiro_adapter.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/kiro_adapter.py`

### Z-Spore/bootstrap.py:36
```python
("engine/opencode_worker.py", "nucleus/Z-Microkernel/organs/opencode_worker.py"),
```
**Path**: `engine/opencode_worker.py`

### Z-Spore/bootstrap.py:36
```python
("engine/opencode_worker.py", "nucleus/Z-Microkernel/organs/opencode_worker.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/opencode_worker.py`

### Z-Spore/bootstrap.py:37
```python
("engine/gemini_worker.py", "nucleus/Z-Microkernel/organs/gemini_worker.py"),
```
**Path**: `engine/gemini_worker.py`

### Z-Spore/bootstrap.py:37
```python
("engine/gemini_worker.py", "nucleus/Z-Microkernel/organs/gemini_worker.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/gemini_worker.py`

### Z-Spore/bootstrap.py:38
```python
("engine/copilot_worker.py", "nucleus/Z-Microkernel/organs/copilot_worker.py"),
```
**Path**: `engine/copilot_worker.py`

### Z-Spore/bootstrap.py:38
```python
("engine/copilot_worker.py", "nucleus/Z-Microkernel/organs/copilot_worker.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/copilot_worker.py`

### Z-Spore/bootstrap.py:39
```python
("engine/leviathan_dashboard.py", "nucleus/Z-Microkernel/organs/leviathan_dashboard.py"),
```
**Path**: `engine/leviathan_dashboard.py`

### Z-Spore/bootstrap.py:39
```python
("engine/leviathan_dashboard.py", "nucleus/Z-Microkernel/organs/leviathan_dashboard.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/leviathan_dashboard.py`

### Z-Spore/bootstrap.py:40
```python
("engine/compute_harvester.py", "nucleus/Z-Microkernel/organs/compute_harvester.py"),
```
**Path**: `engine/compute_harvester.py`

### Z-Spore/bootstrap.py:40
```python
("engine/compute_harvester.py", "nucleus/Z-Microkernel/organs/compute_harvester.py"),
```
**Path**: `nucleus/Z-Microkernel/organs/compute_harvester.py`

### Z-Spore/bootstrap.py:43
```python
("engine/primordial_toolkit.py", "organs/D-Genesis/organs/primordial_toolkit.py"),
```
**Path**: `engine/primordial_toolkit.py`

### Z-Spore/bootstrap.py:43
```python
("engine/primordial_toolkit.py", "organs/D-Genesis/organs/primordial_toolkit.py"),
```
**Path**: `organs/D-Genesis/organs/primordial_toolkit.py`

### Z-Spore/bootstrap.py:44
```python
("engine/resource_telemetry.py", "organs/D-Immunity/organs/resource_telemetry.py"),
```
**Path**: `engine/resource_telemetry.py`

### Z-Spore/bootstrap.py:44
```python
("engine/resource_telemetry.py", "organs/D-Immunity/organs/resource_telemetry.py"),
```
**Path**: `organs/D-Immunity/organs/resource_telemetry.py`

### Z-Spore/bootstrap.py:45
```python
("engine/sync_usage_to_eu.py", "organs/D-Economy/organs/sync_usage_to_eu.py")
```
**Path**: `engine/sync_usage_to_eu.py`

### Z-Spore/bootstrap.py:45
```python
("engine/sync_usage_to_eu.py", "organs/D-Economy/organs/sync_usage_to_eu.py")
```
**Path**: `organs/D-Economy/organs/sync_usage_to_eu.py`

### Z-Spore/genesis.py:7
```python
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
```
**Path**: `../../`

### Z-Spore/genesis.py:7
```python
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
```
**Path**: `../../`

### Z-Spore/genesis.py:8
```python
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../organs/D-Memory/organs')))
```
**Path**: `../../organs/D-Memory/organs`

### Z-Spore/genesis.py:8
```python
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../organs/D-Memory/organs')))
```
**Path**: `../../organs/D-Memory/organs`

### Z-Spore/genesis.py:9
```python
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../nucleus/Z-Microkernel/organs')))
```
**Path**: `../../nucleus/Z-Microkernel/organs`

### Z-Spore/genesis.py:9
```python
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../nucleus/Z-Microkernel/organs')))
```
**Path**: `../../nucleus/Z-Microkernel/organs`

### Z-Spore/genesis.py:10
```python
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../organs/D-Execution/organs/mapping')))
```
**Path**: `../../organs/D-Execution/organs/mapping`

### Z-Spore/genesis.py:10
```python
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../organs/D-Execution/organs/mapping')))
```
**Path**: `../../organs/D-Execution/organs/mapping`

### Z-Spore/genesis.py:11
```python
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../organs/D-Execution/organs/communication')))
```
**Path**: `../../organs/D-Execution/organs/communication`

### Z-Spore/genesis.py:11
```python
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../organs/D-Execution/organs/communication')))
```
**Path**: `../../organs/D-Execution/organs/communication`

### Z-Spore/genesis.py:12
```python
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../organs/D-Immunity/organs')))
```
**Path**: `../../organs/D-Immunity/organs`

### Z-Spore/genesis.py:12
```python
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../organs/D-Immunity/organs')))
```
**Path**: `../../organs/D-Immunity/organs`

### Z-Microkernel/organs/a2a_protocol.py:27
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/a2a_protocol.py:27
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/a2a_protocol.py:68
```python
sys.path.append(os.path.join(os.getcwd(), "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Microkernel/organs/a2a_protocol.py:68
```python
sys.path.append(os.path.join(os.getcwd(), "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Microkernel/organs/a2a_protocol.py:79
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/a2a_protocol.py:79
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/a2a_protocol.py:87
```python
sys.path.append(os.path.join(os.getcwd(), "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Microkernel/organs/a2a_protocol.py:87
```python
sys.path.append(os.path.join(os.getcwd(), "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Microkernel/organs/a2a_protocol.py:89
```python
"energy_ledger", "organs/D-Economy/organs/energy_ledger.py"
```
**Path**: `organs/D-Economy/organs/energy_ledger.py`

### Z-Microkernel/organs/a2a_protocol.py:101
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/a2a_protocol.py:101
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/a2a_protocol.py:103
```python
"capability_registry", "nucleus/Z-Microkernel/organs/capability_registry.py"
```
**Path**: `nucleus/Z-Microkernel/organs/capability_registry.py`

### Z-Microkernel/organs/base_membrane.py:26
```python
db_path = os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Immunity/data/threats.db")
```
**Path**: `organs/D-Immunity/data/threats.db`

### Z-Microkernel/organs/base_membrane.py:26
```python
db_path = os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Immunity/data/threats.db")
```
**Path**: `organs/D-Immunity/data/threats.db`

### Z-Microkernel/organs/compute_harvester.py:22
```python
def __init__(self, cognitive_db="nucleus/Z-Microkernel/data/cognitive.db"):
```
**Path**: `nucleus/Z-Microkernel/data/cognitive.db`

### Z-Microkernel/organs/compute_harvester.py:51
```python
trae_intl = "/Applications/Trae.app/Contents/Resources/app/bin/trae"
```
**Path**: `/Applications/Trae.app/Contents/Resources/app/bin/trae`

### Z-Microkernel/organs/compute_harvester.py:52
```python
trae_cn = "/Applications/Trae CN.app/Contents/Resources/app/bin/trae"
```
**Path**: `/Applications/Trae CN.app/Contents/Resources/app/bin/trae`

### Z-Microkernel/organs/leviathan_dashboard.py:10
```python
self.registry_db = self.root / 'nucleus/Z-Microkernel/data/registry.db'
```
**Path**: `nucleus/Z-Microkernel/data/registry.db`

### Z-Microkernel/organs/leviathan_dashboard.py:11
```python
self.cognitive_db = self.root / 'nucleus/Z-Microkernel/data/cognitive.db'
```
**Path**: `nucleus/Z-Microkernel/data/cognitive.db`

### Z-Microkernel/organs/leviathan_dashboard.py:12
```python
self.economy_db = self.root / 'organs/D-Economy/data/ACT-metabolic.db'
```
**Path**: `organs/D-Economy/data/ACT-metabolic.db`

### Z-Microkernel/organs/primordial_toolkit.py:45
```python
sys.path.append(str(self.root / "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/primordial_toolkit.py:65
```python
elif '/organs/' in str(rel_path): meta['Class'] = 'Organ'
```
**Path**: `/organs/`

### Z-Microkernel/organs/primordial_toolkit.py:66
```python
elif '/data/' in str(rel_path): meta['Class'] = 'Matter'
```
**Path**: `/data/`

### Z-Microkernel/organs/primordial_toolkit.py:67
```python
elif '/rules/' in str(rel_path): meta['Class'] = 'Cell'
```
**Path**: `/rules/`

### Z-Microkernel/organs/capability_registry.py:33
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/capability_registry.py:33
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/capability_registry.py:71
```python
"BOS_REGISTRY_DB", "nucleus/Z-Microkernel/data/registry.db"
```
**Path**: `nucleus/Z-Microkernel/data/registry.db`

### Z-Microkernel/organs/universal_worker.py:33
```python
sys.path.insert(0, os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/universal_worker.py:33
```python
sys.path.insert(0, os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/bootloader.py:25
```python
"nucleus/Z-Microkernel/organs",
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/bootloader.py:26
```python
"organs/D-Genesis/organs",
```
**Path**: `organs/D-Genesis/organs`

### Z-Microkernel/organs/bootloader.py:27
```python
"organs/D-Immunity/organs",
```
**Path**: `organs/D-Immunity/organs`

### Z-Microkernel/organs/bootloader.py:28
```python
"organs/D-Memory/organs",
```
**Path**: `organs/D-Memory/organs`

### Z-Microkernel/organs/bootloader.py:29
```python
"organs/D-Economy/organs",
```
**Path**: `organs/D-Economy/organs`

### Z-Microkernel/organs/bootloader.py:30
```python
"organs/D-Execution/organs",
```
**Path**: `organs/D-Execution/organs`

### Z-Microkernel/organs/bootloader.py:31
```python
"organs/D-Excretion/organs"
```
**Path**: `organs/D-Excretion/organs`

### Z-Microkernel/organs/cognitive_gateway.py:26
```python
super().__init__(metadata_path="nucleus/Z-Microkernel/organs/cognitive_gateway.py")
```
**Path**: `nucleus/Z-Microkernel/organs/cognitive_gateway.py`

### Z-Microkernel/organs/cognitive_gateway.py:27
```python
self.db_path = db_path or os.environ.get("BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db")
```
**Path**: `nucleus/Z-Microkernel/data/cognitive.db`

### Z-Microkernel/organs/gemini_worker.py:7
```python
sys.path.append(os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/gemini_worker.py:7
```python
sys.path.append(os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/gemini_worker.py:18
```python
with open("support/trash/proof/Gemini.txt", "w") as f:
```
**Path**: `support/trash/proof/Gemini.txt`

### Z-Microkernel/organs/gemini_worker.py:18
```python
with open("support/trash/proof/Gemini.txt", "w") as f:
```
**Path**: `support/trash/proof/Gemini.txt`

### Z-Microkernel/organs/membrane_gateway.py:37
```python
sys.path.append(os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Microkernel/organs/membrane_gateway.py:37
```python
sys.path.append(os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Microkernel/organs/membrane_gateway.py:47
```python
parts = uri.replace("bos://", "").split("/")
```
**Path**: `/`

### Z-Microkernel/organs/copilot_worker.py:7
```python
sys.path.append(os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/copilot_worker.py:7
```python
sys.path.append(os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/copilot_worker.py:18
```python
with open("support/trash/proof/Copilot.txt", "w") as f:
```
**Path**: `support/trash/proof/Copilot.txt`

### Z-Microkernel/organs/copilot_worker.py:18
```python
with open("support/trash/proof/Copilot.txt", "w") as f:
```
**Path**: `support/trash/proof/Copilot.txt`

### Z-Microkernel/organs/uri_router.py:52
```python
sys.path.insert(0, 'organs/D-Execution/organs')
```
**Path**: `organs/D-Execution/organs`

### Z-Microkernel/organs/uri_router.py:99
```python
parts = path.split('/')
```
**Path**: `/`

### Z-Microkernel/organs/opencode_worker.py:8
```python
sys.path.append(os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/opencode_worker.py:8
```python
sys.path.append(os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/opencode_worker.py:32
```python
target_path = paths[0] if paths else "support/trash"
```
**Path**: `support/trash`

### Z-Microkernel/organs/llm_adapter.py:34
```python
self.base_url = os.environ.get("BOS_LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
```
**Path**: `/`

### Z-Microkernel/organs/llm_adapter.py:69
```python
"Content-Type": "application/json",
```
**Path**: `application/json`

### Z-Microkernel/organs/kiro_adapter.py:7
```python
sys.path.append(os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/kiro_adapter.py:7
```python
sys.path.append(os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/kiro_adapter.py:20
```python
with open("support/trash/proof/Kiro.txt", "w") as f:
```
**Path**: `support/trash/proof/Kiro.txt`

### Z-Microkernel/organs/kiro_adapter.py:20
```python
with open("support/trash/proof/Kiro.txt", "w") as f:
```
**Path**: `support/trash/proof/Kiro.txt`

### Z-Microkernel/organs/agent_daemon_base.py:49
```python
sys.path.append(os.path.join(self.root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/agent_daemon_base.py:49
```python
sys.path.append(os.path.join(self.root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/agent_daemon_base.py:50
```python
sys.path.append(os.path.join(self.root, "nucleus/Z-Microkernel/organs/sovereign_shield"))
```
**Path**: `nucleus/Z-Microkernel/organs/sovereign_shield`

### Z-Microkernel/organs/agent_daemon_base.py:50
```python
sys.path.append(os.path.join(self.root, "nucleus/Z-Microkernel/organs/sovereign_shield"))
```
**Path**: `nucleus/Z-Microkernel/organs/sovereign_shield`

### Z-Microkernel/organs/agent_daemon_base.py:51
```python
sys.path.append(os.path.join(self.root, "nucleus/Z-Spore/engine"))
```
**Path**: `nucleus/Z-Spore/engine`

### Z-Microkernel/organs/agent_daemon_base.py:51
```python
sys.path.append(os.path.join(self.root, "nucleus/Z-Spore/engine"))
```
**Path**: `nucleus/Z-Spore/engine`

### Z-Microkernel/organs/agent_daemon_base.py:52
```python
sys.path.append(os.path.join(self.root, "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Microkernel/organs/agent_daemon_base.py:52
```python
sys.path.append(os.path.join(self.root, "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Microkernel/organs/agent_daemon_base.py:53
```python
sys.path.append(os.path.join(self.root, "organs/D-Execution"))
```
**Path**: `organs/D-Execution`

### Z-Microkernel/organs/agent_daemon_base.py:53
```python
sys.path.append(os.path.join(self.root, "organs/D-Execution"))
```
**Path**: `organs/D-Execution`

### Z-Microkernel/organs/agent_daemon_base.py:54
```python
sys.path.append(os.path.join(self.root, "organs/D-Immunity/organs"))
```
**Path**: `organs/D-Immunity/organs`

### Z-Microkernel/organs/agent_daemon_base.py:54
```python
sys.path.append(os.path.join(self.root, "organs/D-Immunity/organs"))
```
**Path**: `organs/D-Immunity/organs`

### Z-Microkernel/organs/agent_daemon_base.py:204
```python
db_path = os.path.join(self.root, "organs/D-Execution/data/tasks.db")
```
**Path**: `organs/D-Execution/data/tasks.db`

### Z-Microkernel/organs/agent_daemon_base.py:204
```python
db_path = os.path.join(self.root, "organs/D-Execution/data/tasks.db")
```
**Path**: `organs/D-Execution/data/tasks.db`

### Z-Microkernel/organs/synapse_hub.py:27
```python
super().__init__(metadata_path="nucleus/Z-Microkernel/organs/synapse_hub.py")
```
**Path**: `nucleus/Z-Microkernel/organs/synapse_hub.py`

### Z-Microkernel/organs/synapse_hub.py:31
```python
self.archetype_dir = self.root / "nucleus/Z-Spore/archetypes/synapses"
```
**Path**: `nucleus/Z-Spore/archetypes/synapses`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:29
```python
os.path.join(root, "nucleus/Z-Microkernel/organs"),
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:29
```python
os.path.join(root, "nucleus/Z-Microkernel/organs"),
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:30
```python
os.path.join(root, "nucleus/Z-Spore/engine"),
```
**Path**: `nucleus/Z-Spore/engine`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:30
```python
os.path.join(root, "nucleus/Z-Spore/engine"),
```
**Path**: `nucleus/Z-Spore/engine`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:31
```python
os.path.join(root, "organs/D-Execution"),
```
**Path**: `organs/D-Execution`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:31
```python
os.path.join(root, "organs/D-Execution"),
```
**Path**: `organs/D-Execution`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:32
```python
os.path.join(root, "organs/D-Memory"),
```
**Path**: `organs/D-Memory`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:32
```python
os.path.join(root, "organs/D-Memory"),
```
**Path**: `organs/D-Memory`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:33
```python
os.path.join(root, "organs/D-Immunity"),
```
**Path**: `organs/D-Immunity`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:33
```python
os.path.join(root, "organs/D-Immunity"),
```
**Path**: `organs/D-Immunity`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:34
```python
os.path.join(root, "organs/D-Economy/organs"),
```
**Path**: `organs/D-Economy/organs`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:34
```python
os.path.join(root, "organs/D-Economy/organs"),
```
**Path**: `organs/D-Economy/organs`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:35
```python
os.path.join(root, "organs/D-Execution/organs"),
```
**Path**: `organs/D-Execution/organs`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:35
```python
os.path.join(root, "organs/D-Execution/organs"),
```
**Path**: `organs/D-Execution/organs`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:36
```python
os.path.join(root, "organs/D-Memory/organs"),
```
**Path**: `organs/D-Memory/organs`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:36
```python
os.path.join(root, "organs/D-Memory/organs"),
```
**Path**: `organs/D-Memory/organs`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:37
```python
os.path.join(root, "organs/D-Immunity/organs"),
```
**Path**: `organs/D-Immunity/organs`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:37
```python
os.path.join(root, "organs/D-Immunity/organs"),
```
**Path**: `organs/D-Immunity/organs`

### Z-Microkernel/organs/sovereign_shield/rule_interceptor.py:67
```python
self.matrix_path = self.root / "nucleus/Z-Microkernel/data/rule_matrix.json"
```
**Path**: `nucleus/Z-Microkernel/data/rule_matrix.json`

### Z-Spore/init/base_membrane.py:26
```python
db_path = os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Immunity/data/threats.db")
```
**Path**: `organs/D-Immunity/data/threats.db`

### Z-Spore/init/base_membrane.py:26
```python
db_path = os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Immunity/data/threats.db")
```
**Path**: `organs/D-Immunity/data/threats.db`

### Z-Spore/init/bootloader.py:25
```python
"nucleus/Z-Microkernel/organs",
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/init/bootloader.py:26
```python
"organs/D-Genesis/organs",
```
**Path**: `organs/D-Genesis/organs`

### Z-Spore/init/bootloader.py:27
```python
"organs/D-Immunity/organs",
```
**Path**: `organs/D-Immunity/organs`

### Z-Spore/init/bootloader.py:28
```python
"organs/D-Memory/organs",
```
**Path**: `organs/D-Memory/organs`

### Z-Spore/init/bootloader.py:29
```python
"organs/D-Economy/organs",
```
**Path**: `organs/D-Economy/organs`

### Z-Spore/init/bootloader.py:30
```python
"organs/D-Execution/organs",
```
**Path**: `organs/D-Execution/organs`

### Z-Spore/init/bootloader.py:31
```python
"organs/D-Excretion/organs"
```
**Path**: `organs/D-Excretion/organs`

### Z-Spore/engine/a2a_protocol.py:27
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/a2a_protocol.py:27
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/a2a_protocol.py:68
```python
sys.path.append(os.path.join(os.getcwd(), "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Spore/engine/a2a_protocol.py:68
```python
sys.path.append(os.path.join(os.getcwd(), "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Spore/engine/a2a_protocol.py:79
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/a2a_protocol.py:79
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/a2a_protocol.py:87
```python
sys.path.append(os.path.join(os.getcwd(), "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Spore/engine/a2a_protocol.py:87
```python
sys.path.append(os.path.join(os.getcwd(), "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Spore/engine/a2a_protocol.py:89
```python
"energy_ledger", "organs/D-Economy/organs/energy_ledger.py"
```
**Path**: `organs/D-Economy/organs/energy_ledger.py`

### Z-Spore/engine/a2a_protocol.py:101
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/a2a_protocol.py:101
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/a2a_protocol.py:103
```python
"capability_registry", "nucleus/Z-Microkernel/organs/capability_registry.py"
```
**Path**: `nucleus/Z-Microkernel/organs/capability_registry.py`

### Z-Spore/engine/compute_harvester.py:22
```python
def __init__(self, cognitive_db="nucleus/Z-Microkernel/data/cognitive.db"):
```
**Path**: `nucleus/Z-Microkernel/data/cognitive.db`

### Z-Spore/engine/compute_harvester.py:51
```python
trae_intl = "/Applications/Trae.app/Contents/Resources/app/bin/trae"
```
**Path**: `/Applications/Trae.app/Contents/Resources/app/bin/trae`

### Z-Spore/engine/compute_harvester.py:52
```python
trae_cn = "/Applications/Trae CN.app/Contents/Resources/app/bin/trae"
```
**Path**: `/Applications/Trae CN.app/Contents/Resources/app/bin/trae`

### Z-Spore/engine/leviathan_dashboard.py:10
```python
self.registry_db = self.root / 'nucleus/Z-Microkernel/data/registry.db'
```
**Path**: `nucleus/Z-Microkernel/data/registry.db`

### Z-Spore/engine/leviathan_dashboard.py:11
```python
self.cognitive_db = self.root / 'nucleus/Z-Microkernel/data/cognitive.db'
```
**Path**: `nucleus/Z-Microkernel/data/cognitive.db`

### Z-Spore/engine/leviathan_dashboard.py:12
```python
self.economy_db = self.root / 'organs/D-Economy/data/ACT-metabolic.db'
```
**Path**: `organs/D-Economy/data/ACT-metabolic.db`

### Z-Spore/engine/primordial_toolkit.py:45
```python
sys.path.append(str(self.root / "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/primordial_toolkit.py:65
```python
elif '/organs/' in str(rel_path): meta['Class'] = 'Organ'
```
**Path**: `/organs/`

### Z-Spore/engine/primordial_toolkit.py:66
```python
elif '/data/' in str(rel_path): meta['Class'] = 'Matter'
```
**Path**: `/data/`

### Z-Spore/engine/primordial_toolkit.py:67
```python
elif '/rules/' in str(rel_path): meta['Class'] = 'Cell'
```
**Path**: `/rules/`

### Z-Spore/engine/capability_registry.py:33
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/capability_registry.py:33
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/capability_registry.py:71
```python
"BOS_REGISTRY_DB", "nucleus/Z-Microkernel/data/registry.db"
```
**Path**: `nucleus/Z-Microkernel/data/registry.db`

### Z-Spore/engine/cognitive_gateway.py:26
```python
super().__init__(metadata_path="nucleus/Z-Microkernel/organs/cognitive_gateway.py")
```
**Path**: `nucleus/Z-Microkernel/organs/cognitive_gateway.py`

### Z-Spore/engine/cognitive_gateway.py:27
```python
self.db_path = db_path or os.environ.get("BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db")
```
**Path**: `nucleus/Z-Microkernel/data/cognitive.db`

### Z-Spore/engine/causality_resonance_engine.py:118
```python
if authority_ref.upper() in ("SELF", "N/A", "") or authority_ref.startswith("http"):
```
**Path**: `N/A`

### Z-Spore/engine/gemini_worker.py:7
```python
sys.path.append(os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/gemini_worker.py:7
```python
sys.path.append(os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/gemini_worker.py:18
```python
with open("support/trash/proof/Gemini.txt", "w") as f:
```
**Path**: `support/trash/proof/Gemini.txt`

### Z-Spore/engine/gemini_worker.py:18
```python
with open("support/trash/proof/Gemini.txt", "w") as f:
```
**Path**: `support/trash/proof/Gemini.txt`

### Z-Spore/engine/sync_usage_to_eu.py:26
```python
self.cognitive_db = os.environ.get("BOS_COGNITIVE_DB", "nucleus/Z-Microkernel/data/cognitive.db")
```
**Path**: `nucleus/Z-Microkernel/data/cognitive.db`

### Z-Spore/engine/membrane_gateway.py:37
```python
sys.path.append(os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Spore/engine/membrane_gateway.py:37
```python
sys.path.append(os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Spore/engine/membrane_gateway.py:47
```python
parts = uri.replace("bos://", "").split("/")
```
**Path**: `/`

### Z-Spore/engine/vector_indexer.py:22
```python
def __init__(self, hifi_path: str = "support/docs/full_system.hifi.json"):
```
**Path**: `support/docs/full_system.hifi.json`

### Z-Spore/engine/vector_indexer.py:24
```python
self.db_path = "organs/D-Memory/data/semantic_index.db"
```
**Path**: `organs/D-Memory/data/semantic_index.db`

### Z-Spore/engine/copilot_worker.py:7
```python
sys.path.append(os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/copilot_worker.py:7
```python
sys.path.append(os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/copilot_worker.py:18
```python
with open("support/trash/proof/Copilot.txt", "w") as f:
```
**Path**: `support/trash/proof/Copilot.txt`

### Z-Spore/engine/copilot_worker.py:18
```python
with open("support/trash/proof/Copilot.txt", "w") as f:
```
**Path**: `support/trash/proof/Copilot.txt`

### Z-Spore/engine/uri_router.py:99
```python
parts = path.split('/')
```
**Path**: `/`

### Z-Spore/engine/opencode_worker.py:8
```python
sys.path.append(os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/opencode_worker.py:8
```python
sys.path.append(os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/opencode_worker.py:32
```python
target_path = paths[0] if paths else "support/trash"
```
**Path**: `support/trash`

### Z-Spore/engine/llm_adapter.py:34
```python
self.base_url = os.environ.get("BOS_LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
```
**Path**: `/`

### Z-Spore/engine/llm_adapter.py:69
```python
"Content-Type": "application/json",
```
**Path**: `application/json`

### Z-Spore/engine/kiro_adapter.py:7
```python
sys.path.append(os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/kiro_adapter.py:7
```python
sys.path.append(os.path.join(root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/kiro_adapter.py:20
```python
with open("support/trash/proof/Kiro.txt", "w") as f:
```
**Path**: `support/trash/proof/Kiro.txt`

### Z-Spore/engine/kiro_adapter.py:20
```python
with open("support/trash/proof/Kiro.txt", "w") as f:
```
**Path**: `support/trash/proof/Kiro.txt`

### Z-Spore/engine/agent_daemon_base.py:49
```python
sys.path.append(os.path.join(self.root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/agent_daemon_base.py:49
```python
sys.path.append(os.path.join(self.root, "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/engine/agent_daemon_base.py:50
```python
sys.path.append(os.path.join(self.root, "nucleus/Z-Microkernel/organs/sovereign_shield"))
```
**Path**: `nucleus/Z-Microkernel/organs/sovereign_shield`

### Z-Spore/engine/agent_daemon_base.py:50
```python
sys.path.append(os.path.join(self.root, "nucleus/Z-Microkernel/organs/sovereign_shield"))
```
**Path**: `nucleus/Z-Microkernel/organs/sovereign_shield`

### Z-Spore/engine/agent_daemon_base.py:51
```python
sys.path.append(os.path.join(self.root, "nucleus/Z-Spore/engine"))
```
**Path**: `nucleus/Z-Spore/engine`

### Z-Spore/engine/agent_daemon_base.py:51
```python
sys.path.append(os.path.join(self.root, "nucleus/Z-Spore/engine"))
```
**Path**: `nucleus/Z-Spore/engine`

### Z-Spore/engine/agent_daemon_base.py:52
```python
sys.path.append(os.path.join(self.root, "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Spore/engine/agent_daemon_base.py:52
```python
sys.path.append(os.path.join(self.root, "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Spore/engine/agent_daemon_base.py:53
```python
sys.path.append(os.path.join(self.root, "organs/D-Execution"))
```
**Path**: `organs/D-Execution`

### Z-Spore/engine/agent_daemon_base.py:53
```python
sys.path.append(os.path.join(self.root, "organs/D-Execution"))
```
**Path**: `organs/D-Execution`

### Z-Spore/engine/agent_daemon_base.py:54
```python
sys.path.append(os.path.join(self.root, "organs/D-Immunity/organs"))
```
**Path**: `organs/D-Immunity/organs`

### Z-Spore/engine/agent_daemon_base.py:54
```python
sys.path.append(os.path.join(self.root, "organs/D-Immunity/organs"))
```
**Path**: `organs/D-Immunity/organs`

### Z-Spore/engine/agent_daemon_base.py:204
```python
db_path = os.path.join(self.root, "organs/D-Execution/data/tasks.db")
```
**Path**: `organs/D-Execution/data/tasks.db`

### Z-Spore/engine/agent_daemon_base.py:204
```python
db_path = os.path.join(self.root, "organs/D-Execution/data/tasks.db")
```
**Path**: `organs/D-Execution/data/tasks.db`

### Z-Spore/engine/synapse_hub.py:27
```python
super().__init__(metadata_path="nucleus/Z-Microkernel/organs/synapse_hub.py")
```
**Path**: `nucleus/Z-Microkernel/organs/synapse_hub.py`

### Z-Spore/engine/synapse_hub.py:31
```python
self.archetype_dir = self.root / "nucleus/Z-Spore/archetypes/synapses"
```
**Path**: `nucleus/Z-Spore/archetypes/synapses`

### Z-Spore/archetypes/organs/capability_registry.py:33
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/archetypes/organs/capability_registry.py:33
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/archetypes/organs/energy_ledger.py:25
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/archetypes/organs/energy_ledger.py:25
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/archetypes/organs/energy_ledger.py:77
```python
"BOS_ECONOMY_DB", "organs/D-Economy/data/ACT-metabolic.db"
```
**Path**: `organs/D-Economy/data/ACT-metabolic.db`

### Z-Spore/archetypes/organs/holo_memory.py:30
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/archetypes/organs/holo_memory.py:30
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/archetypes/organs/holo_memory.py:68
```python
self.db_path = db_path or os.environ.get("BOS_MEMORY_DB", "organs/D-Memory/data/ACT-memory.db")
```
**Path**: `organs/D-Memory/data/ACT-memory.db`

### Z-Spore/archetypes/organs/execution_scheduler.py:30
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/archetypes/organs/execution_scheduler.py:30
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/archetypes/organs/execution_scheduler.py:46
```python
self.db_path = db_path or os.environ.get("BOS_TASK_DB", "organs/D-Execution/data/task_state.db")
```
**Path**: `organs/D-Execution/data/task_state.db`

### Z-Spore/archetypes/organs/execution_scheduler.py:48
```python
"BOS_SANDBOX_DIR", "organs/D-Execution/data/sandboxes/"
```
**Path**: `organs/D-Execution/data/sandboxes/`

### Z-Spore/archetypes/organs/causality_resonance_engine.py:118
```python
if authority_ref.upper() in ("SELF", "N/A", "") or authority_ref.startswith("http"):
```
**Path**: `N/A`

### Z-Spore/archetypes/organs/membrane_gateway.py:37
```python
sys.path.append(os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Spore/archetypes/organs/membrane_gateway.py:37
```python
sys.path.append(os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Economy/organs"))
```
**Path**: `organs/D-Economy/organs`

### Z-Spore/archetypes/organs/membrane_gateway.py:47
```python
parts = uri.replace("bos://", "").split("/")
```
**Path**: `/`

### Z-Spore/archetypes/organs/immunity_guard.py:28
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/archetypes/organs/immunity_guard.py:28
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/archetypes/organs/immunity_guard.py:63
```python
self.db_path = db_path or os.environ.get("BOS_AUDIT_DB", "organs/D-Immunity/data/audit_log.db")
```
**Path**: `organs/D-Immunity/data/audit_log.db`

### Z-Spore/archetypes/organs/immunity_guard.py:64
```python
self.quarantine_dir = os.environ.get("BOS_QUARANTINE_DIR", "organs/D-Immunity/data/quarantine/")
```
**Path**: `organs/D-Immunity/data/quarantine/`

### Z-Spore/archetypes/organs/immunity_guard.py:201
```python
spec = importlib.util.spec_from_file_location("energy_ledger", "organs/D-Economy/organs/energy_ledger.py")
```
**Path**: `organs/D-Economy/organs/energy_ledger.py`

### Z-Spore/archetypes/organs/synapse_ollama.py:38
```python
req.add_header("Content-Type", "application/json")
```
**Path**: `application/json`

### Z-Spore/archetypes/organs/synapse_ollama.py:95
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/archetypes/organs/synapse_ollama.py:95
```python
sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/archetypes/organs/kiro_adapter.py:83
```python
persona="理论模型师/立法者",
```
**Path**: `理论模型师/立法者`

### Z-Spore/archetypes/life/grand_cycle.py:20
```python
sys.path.append("nucleus/Z-Microkernel/organs")
```
**Path**: `nucleus/Z-Microkernel/organs`

### Z-Spore/archetypes/life/grand_cycle.py:21
```python
sys.path.append("organs/D-Genesis/organs")
```
**Path**: `organs/D-Genesis/organs`

