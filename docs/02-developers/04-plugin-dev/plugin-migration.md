---
Type: Documentation
Status: ACTIVE
Version: 1.2.0
Owner: "@Prime"
Layer: L3
Domain: Developer-Guide
Summary: Migration Guide - Convert BosPlugin/ISynapseWorker to UnifiedExtension with productized lifecycle controls
Tags: [migration, extension, plugin, worker, upgrade, cli]
Authority: docs/AGENTS.md
---

# Extension Migration Guide

## Ecosystem boundary notice

> **Runtime core default path**: `CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers`
>
> Plugin/extension is an **ecosystem growth surface** (`emerging` maturity). It is opt-in via package lifecycle, not baseline runtime core. Keep the core task/daemon route as the production fallback.
>
> **Minimum supported journey — Plugin**: `discover -> install -> verify -> activate`  
> **Fallback**: disable plugin, restore known-good version, return to core task/call route  
> **Journey ID**: `plugin-min-supported-journey`  
> **Primary actor**: builder  
> **Proof artifact**: `docs/04-releases/_truth/plugin-lifecycle-productization.json`
>
> For readiness, rollback, and fail-close posture, see:
> - `docs/03-operations/ecosystem-productization-profile.md`
> - `docs/03-operations/ecosystem-rollback-runbook.md` (Plugin rollback path section)

## Plugin Golden Path

> One-stop reference for a builder starting from scratch.

| Element | Value |
|---|---|
| **Canonical entrypoint** | `docs/02-developers/04-plugin-dev/plugin-migration.md` (this file) |
| **Starter sample** | `config/plugins/examples/file_reader/` — minimal `plugin.yaml` + `__init__.py` you can copy |
| **Smoke validation commands** | See block below |
| **Rollback / fail-close path** | `docs/03-operations/ecosystem-rollback-runbook.md` → Plugin rollback path section |
| **Readiness / governance cues** | `docs/03-operations/ecosystem-governance-readiness.md` |
| **Proof artifact** | `docs/04-releases/_truth/plugin-lifecycle-productization.json` |
| **Ecosystem boundary** | Plugin is bounded ecosystem growth (`emerging`), **not** baseline runtime core. Core path: `CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers`. |

### Smoke validation commands

```bash
# 1. Validate manifest and package before any activation
bos ext validate ./my-extension

# 2. Install without activating (safe staging step)
bos ext install ./my-extension --no-activate

# 3. Confirm installation status
bos ext info my-extension

# 4. Activate once validate and info both pass
bos ext activate my-extension
```

### Rollback route (summary)

If anything goes wrong after activation, fail close immediately:

```bash
bos ext deactivate <plugin-id>   # stop plugin exposure
bos pulse --follow               # confirm traffic returned to core path
bos health                       # confirm system healthy
```

Full rollback decision tree: `docs/03-operations/ecosystem-rollback-runbook.md`

---

## Fail-close and rollback

| Condition | Fail-close or degrade? | Operator action | Rollback target | Required evidence |
|---|---|---|---|---|
| Production-critical plugin + signature/scorecard/policy failure | Fail-close | Deactivate plugin immediately | Core task/call route | Incident record + owner ack |
| Production-critical plugin + error budget breach | Fail-close | Deactivate plugin; restore known-good | Core task/call route | Error budget snapshot |
| Non-critical pilot plugin + degradation signal | Degrade allowed with explicit risk label | Add risk label; document CLI fallback | Core task/call route | Risk declaration + fallback doc |
| Rollback rehearsal missing for production-critical | Fail-close | Block promotion; require rehearsal | n/a | Rollback rehearsal record |

Machine-readable contract: `docs/04-releases/_truth/ecosystem-fail-close-contract.json`

## Overview

This guide helps you migrate existing `BosPlugin` and `ISynapseWorker` implementations to the new `UnifiedExtension` interface.

### Why Migrate?

| Feature | Old (Plugin/Worker) | New (UnifiedExtension) |
|---------|---------------------|------------------------|
| Installation | Manual copy | `bos ext install` |
| Distribution | Manual | Market + Git + Federation |
| Security | Basic | TL0-TL5 threat levels |
| EU Tracking | Manual | Automatic |
| Lifecycle | Fragmented | Unified |
| Updates | Manual | `bos ext update` |

### Migration Timeline

```
Week 1: Learn UnifiedExtension API
Week 2: Migrate core functionality
Week 3: Add manifest.json and test
Week 4: Publish to market
```

## Quick Migration Checklist

```bash
□ Update imports
□ Convert class definition
□ Create manifest.json
□ Migrate lifecycle methods
□ Add EU tracking
□ Update error handling
□ Test locally
□ Sign and publish
```

## Plugin Lifecycle Productization (G7)

Use this lifecycle contract for production-facing plugin rollout decisions:

| Phase | Goal | Risk Levels | Governance Hook | Rollback Condition |
|---|---|---|---|---|
| discover | Confirm plugin fit, owner, and blast radius | low, medium | Catalog review + owner assignment | Owner missing or discovery evidence incomplete |
| install | Install artifact without activation | low, medium | Package integrity + compatibility check | Install validation fails |
| verify | Validate runtime, security, and policy gates | medium, high | Governance scorecard + smoke verification | Health/regression/policy checks fail |
| activate | Enable plugin for declared route/audience | medium, high, critical | Change approval + runtime monitoring hook | Error budget breach, sustained degradation, or policy violation |
| rollback | Return to known-good baseline | high, critical | Incident/operations acknowledgment + post-rollback verification | Rollback incomplete or baseline health not restored |

Machine-readable source of truth:

- `docs/04-releases/_truth/plugin-lifecycle-productization.json`

## Step-by-Step Migration

### Step 1: Update Imports

**Before:**
```python
from nucleus.interfaces.plugin import BosPlugin
from nucleus.interfaces.worker import ISynapseWorker, MessageEnvelope, Receipt
```

**After:**
```python
from organs.D_Execution.organs.extension_interface import (
    UnifiedExtension,
    AgentCard,
    InstallContext,
)
```

### Step 2: Convert Class Definition

#### From BosPlugin

**Before:**
```python
class MyPlugin(BosPlugin):
    def __init__(self):
        self.plugin_id = "my-plugin"
        self.version = "1.0.0"
        self.description = "Does something useful"
        self.author = "Your Name"
    
    def initialize(self, config: dict) -> bool:
        """Setup plugin."""
        self.config = config
        self.logger.info(f"Initializing {self.plugin_id}")
        # Setup code...
        return True
    
    def execute(self, context: dict) -> dict:
        """Execute plugin logic."""
        input_data = context.get("input")
        result = self.process(input_data)
        return {"result": result}
    
    def shutdown(self):
        """Cleanup."""
        self.logger.info(f"Shutting down {self.plugin_id}")
        # Cleanup code...
```

**After:**
```python
class MyExtension(UnifiedExtension):
    # Class attributes replace __init__ config
    extension_id = "my-plugin"  # Same as plugin_id
    extension_version = "1.0.0"  # Same as version
    extension_tags = ["processing", "data"]  # Add capabilities
    
    async def on_install(self, ctx: InstallContext) -> None:
        """Called once when extension is installed."""
        # Rarely needed - use on_activate instead
        pass
    
    async def on_activate(self, config: dict) -> bool:
        """Called when extension is activated (replaces initialize)."""
        self.config = config
        self.logger.info(f"Activating {self.extension_id}")
        # Migrate initialize() code here
        return True
    
    async def on_uninstall(self) -> None:
        """Called when extension is removed (replaces shutdown)."""
        self.logger.info(f"Uninstalling {self.extension_id}")
        # Migrate shutdown() code here
    
    async def execute(self, task: dict, context: dict) -> dict:
        """Execute extension logic (replaces execute)."""
        # Context structure is similar
        input_data = task.get("input")
        result = await self.process(input_data)
        
        # Track EU consumption
        eu_spent = self._calculate_eu_cost(input_data)
        self.record_eu_consumption(eu_spent)
        
        return {
            "output": result,
            "status": "success",
            "eu_spent": eu_spent
        }
    
    def describe(self) -> AgentCard:
        """Describe capabilities for the swarm."""
        return AgentCard(
            capabilities=self.extension_tags,
            cost_class="standard",  # low/medium/high
            mode="active",  # active/passive
            max_eu_budget=100.0
        )
    
    async def health(self) -> dict:
        """Health check - optional but recommended."""
        return {
            "healthy": True,
            "metrics": {"cpu": 0.5, "memory": 0.3}
        }
```

#### From ISynapseWorker

**Before:**
```python
from nucleus.interfaces.worker import ISynapseWorker, MessageEnvelope, Receipt

class MyWorker(ISynapseWorker):
    worker_id = "my-worker"
    capabilities = ["compute", "analyze"]
    
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.state = "idle"
    
    async def work(self, envelope: MessageEnvelope) -> Receipt:
        """Process work envelope."""
        self.state = "working"
        try:
            payload = envelope.payload
            result = await self.process(payload)
            self.state = "idle"
            return Receipt(
                success=True,
                result=result,
                eu_consumed=envelope.eu_budget * 0.1
            )
        except Exception as e:
            self.state = "error"
            return Receipt(success=False, error=str(e))
    
    def health(self) -> dict:
        return {"status": "healthy", "state": self.state}
    
    def describe(self) -> dict:
        return {
            "capabilities": self.capabilities,
            "cost_class": "standard",
            "mode": "active"
        }
```

**After:**
```python
from organs.D_Execution.organs.extension_interface import (
    UnifiedExtension, AgentCard
)

class MyExtension(UnifiedExtension):
    extension_id = "my-worker"  # Same as worker_id
    extension_version = "1.0.0"
    extension_tags = ["compute", "analyze"]  # Same as capabilities
    
    async def on_activate(self, config: dict) -> bool:
        """Initialize worker state."""
        self.config = config
        self.state = "idle"
        return True
    
    async def execute(self, task: dict, context: dict) -> dict:
        """Process task (replaces work method)."""
        self.state = "working"
        try:
            # task is similar to envelope.payload
            input_data = task.get("input")
            result = await self.process(input_data)
            
            # EU budget is available in context
            eu_budget = context.get("eu_budget", 100.0)
            eu_spent = eu_budget * 0.1
            self.record_eu_consumption(eu_spent)
            
            self.state = "idle"
            return {
                "output": result,
                "status": "success",
                "eu_spent": eu_spent
            }
        except Exception as e:
            self.state = "error"
            raise ExecutionError(f"Processing failed: {e}")
    
    def describe(self) -> AgentCard:
        """Describe capabilities."""
        return AgentCard(
            capabilities=self.extension_tags,
            cost_class="standard",
            mode="active",
            max_eu_budget=100.0
        )
    
    async def health(self) -> dict:
        return {"healthy": True, "state": self.state}
```

### Step 3: Create manifest.json

Create a new `manifest.json` file alongside your extension code:

```json
{
  "id": "my-extension",
  "name": "My Extension",
  "version": "1.0.0",
  "description": "What this extension does",
  "author": "Your Name",
  "author_pubkey": "",
  "capabilities": ["compute", "analyze"],
  "tags": ["compute", "analysis"],
  "eu_cost": 10.0,
  "min_bos_version": "8.0.0",
  "max_bos_version": null,
  "dependencies": [],
  "permissions": [],
  "requires_network": false
}
```

#### Mapping from Old to New

| Old (BosPlugin) | New (manifest.json) |
|-----------------|---------------------|
| `plugin_id` | `id` |
| `version` | `version` |
| `description` | `description` |
| `author` | `author` |

| Old (ISynapseWorker) | New (manifest.json) |
|----------------------|---------------------|
| `worker_id` | `id` |
| `capabilities` | `capabilities` |
| `tags` | `tags` |

### Step 4: Update Configuration

**Before:**
```python
config = {
    "plugin_name": "my-plugin",
    "log_level": "info",
    "timeout": 30
}
```

**After:**
```python
config = {
    "extension_id": "my-extension",
    "log_level": "info",
    "timeout": 30,
    "max_eu": 100.0  # Add EU budget
}
```

### Step 5: Handle EU Budget

UnifiedExtension automatically checks EU budgets:

```python
async def execute(self, task: dict, context: dict) -> dict:
    # EU budget is automatically checked before execute() is called
    # If insufficient EU, execute() won't be called
    
    # Track EU consumption
    eu_spent = self._calculate_eu_cost(task)
    self.record_eu_consumption(eu_spent)
    
    # Check remaining budget
    remaining = self.current_eu
    if remaining < eu_spent * 2:  # Warn if running low
        self.logger.warning(f"EU budget low: {remaining}")
    
    # ... rest of execution
    return {"output": result}
```

### Step 6: Update Error Handling

**Before:**
```python
def execute(self, context: dict) -> dict:
    try:
        result = self.process()
        return {"success": True, "data": result}
    except Exception as e:
        return {"success": False, "error": str(e)}
```

**After:**
```python
async def execute(self, task: dict, context: dict) -> dict:
    try:
        result = await self.process()
        return {"status": "success", "output": result}
    except ExtensionError as e:
        # Use proper extension error types
        raise ExecutionError(f"Processing failed: {e}")
    except Exception as e:
        # Unexpected errors are logged automatically
        self.logger.exception("Unexpected error in execute")
        raise
```

## Migration Examples

### Example 1: Simple Calculator Plugin

**Before:**
```python
class CalculatorPlugin(BosPlugin):
    def __init__(self):
        self.plugin_id = "calculator"
        self.version = "1.0.0"
    
    def execute(self, context: dict) -> dict:
        a = context.get("a", 0)
        b = context.get("b", 0)
        op = context.get("operation", "add")
        
        if op == "add":
            result = a + b
        elif op == "multiply":
            result = a * b
        else:
            result = None
        
        return {"result": result}
```

**After:**
```python
class CalculatorExtension(UnifiedExtension):
    extension_id = "calculator"
    extension_version = "1.0.0"
    extension_tags = ["math", "compute"]
    
    async def execute(self, task: dict, context: dict) -> dict:
        params = task.get("input", {})
        a = params.get("a", 0)
        b = params.get("b", 0)
        op = params.get("operation", "add")
        
        if op == "add":
            result = a + b
        elif op == "multiply":
            result = a * b
        else:
            raise ExecutionError(f"Unknown operation: {op}")
        
        # Track minimal EU cost
        self.record_eu_consumption(0.1)
        
        return {"output": {"result": result}}
```

**manifest.json:**
```json
{
  "id": "calculator",
  "name": "Calculator Extension",
  "version": "1.0.0",
  "description": "Simple calculator with add/multiply operations",
  "author": "Your Name",
  "capabilities": ["math", "compute"],
  "tags": ["math", "utility"],
  "eu_cost": 0.1,
  "min_bos_version": "8.0.0"
}
```

### Example 2: Data Processing Worker

**Before:**
```python
class DataProcessorWorker(ISynapseWorker):
    worker_id = "data-processor"
    capabilities = ["data-cleaning", "validation"]
    
    async def work(self, envelope: MessageEnvelope) -> Receipt:
        data = envelope.payload.get("data")
        cleaned = self.clean_data(data)
        return Receipt(
            success=True,
            result={"cleaned": cleaned}
        )
    
    def clean_data(self, data: list) -> list:
        return [d for d in data if d is not None]
```

**After:**
```python
class DataProcessorExtension(UnifiedExtension):
    extension_id = "data-processor"
    extension_version = "1.0.0"
    extension_tags = ["data-cleaning", "validation"]
    
    def describe(self) -> AgentCard:
        return AgentCard(
            capabilities=self.extension_tags,
            cost_class="standard",
            mode="active",
            max_eu_budget=50.0
        )
    
    async def execute(self, task: dict, context: dict) -> dict:
        data = task.get("input", {}).get("data", [])
        
        if not isinstance(data, list):
            raise ExecutionError("Input must be a list")
        
        cleaned = self.clean_data(data)
        
        # Track EU based on data size
        eu_spent = len(data) * 0.1
        self.record_eu_consumption(eu_spent)
        
        return {
            "output": {"cleaned": cleaned},
            "eu_spent": eu_spent
        }
    
    def clean_data(self, data: list) -> list:
        return [d for d in data if d is not None]
```

## Testing Migration

```bash
# 1. Install locally for testing
bos ext install ./my-extension --no-activate

# 2. Check info
bos ext info my-extension

# 3. Activate
bos ext activate my-extension

# 4. Test execution
bos call bos://execution/extension/my-extension/execute \
  --payload '{"input": {"a": 5, "b": 3, "operation": "add"}}'

# 5. View logs
bos logs --extension my-extension

# 6. Check EU consumption
bos ext info my-extension

# 7. Deactivate and remove
bos ext deactivate my-extension
bos ext remove my-extension
```

## Backward Compatibility

During migration, use `PluginWorkerBridge` for gradual transition:

```python
from organs.D_Execution.organs.extension_interface import PluginWorkerBridge

# Wrap old plugin
old_plugin = MyOldPlugin()
bridge = PluginWorkerBridge(old_plugin)

# Use as UnifiedExtension
result = await bridge.execute(task, context)
```

## Publishing After Migration

```bash
# 1. Validate extension
bos ext validate ./my-extension

# 2. Sign extension
bos ext sign ./my-extension

# 3. Test install from signed package
bos ext install ./my-extension.zip

# 4. Publish to market
bos ext publish ./my-extension
```

## Troubleshooting Migration

### "Extension not found"

- Ensure `extension_id` matches `manifest.json` `id` field exactly
- Check case sensitivity
- Verify file structure

### "EU budget exceeded"

- Add `max_eu_budget` to config
- Reduce consumption in `execute()`
- Check `record_eu_consumption()` calls

### "Sandbox violation"

- Check permissions in manifest match actual access patterns
- Add required permissions to manifest
- Test with `--sandbox basic` first

### "Import error"

- Update imports to use new paths:
  - `organs.D_Execution.organs.extension_interface`
  - `organs.D_Execution.organs.extension_loader`
- Remove old imports:
  - `nucleus.interfaces.plugin`
  - `nucleus.interfaces.worker`

## Migration Checklist

```markdown
- [ ] Class inherits from `UnifiedExtension`
- [ ] `extension_id` defined as class attribute
- [ ] `extension_version` defined as class attribute  
- [ ] `extension_tags` defined as class attribute
- [ ] `manifest.json` created with all required fields
- [ ] `on_activate()` replaces `initialize()`
- [ ] `on_uninstall()` replaces `shutdown()`
- [ ] `execute()` is async
- [ ] `describe()` returns `AgentCard`
- [ ] EU consumption tracked with `record_eu_consumption()`
- [ ] Error handling updated
- [ ] Tests updated
- [ ] Documentation updated
- [ ] Extension validated (`bos ext validate`)
- [ ] Extension signed (`bos ext sign`)
- [ ] Extension tested locally
- [ ] Extension published
```

## See Also

- Extension User Guide
- Extension CLI Reference
- Extension API Reference
- Security Best Practices
