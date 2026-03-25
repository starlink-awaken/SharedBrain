---
Type: Documentation
Status: ACTIVE
Version: 1.1.0
Owner: "@Prime"
Layer: L3
Domain: User-Guide
Summary: Extension Framework User Guide - Installing, developing, and publishing extensions
Tags: [extension, guide, user, market, development, cli]
---

# Extension Framework User Guide

## Overview

The B-OS Extension Framework provides a unified way to extend system capabilities through extensions from multiple sources:

| Source | Description | Use Case |
|--------|-------------|----------|
| **Market** | Centralized extension marketplace | Installing published extensions |
| **Git** | Direct from version control | Development, bleeding-edge features |
| **Federation** | Peer-to-peer extension sharing | Enterprise, offline environments |
| **Local** | Manual installation | Testing, private extensions |

## Quick Reference Card

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                         EXTENSION CLI QUICK REFERENCE                        ║
╚══════════════════════════════════════════════════════════════════════════════╝

INSTALLATION
  bos ext install <market-id>              Install from market
  bos ext install <git-url>                Install from Git repository
  bos ext install <url> --ref v1.2.0       Install specific tag/branch
  bos ext install federation://node/ext    Install from peer node

MANAGEMENT
  bos ext list                             List installed extensions
  bos ext list --json                      Output as JSON
  bos ext info <id>                        Show extension details
  bos ext update <id>                      Update single extension
  bos ext update all                       Update all extensions
  bos ext remove <id>                      Remove extension
  bos ext activate <id>                    Activate extension
  bos ext deactivate <id>                  Deactivate extension

DISCOVERY
  bos ext search <query>                   Search market
  bos ext search <query> --capability ml   Filter by capability
  bos ext discover                         Discover from federation
  bos ext discover --min-reputation 0.8    Filter by reputation

GIT WORKFLOW
  bos ext git clone <url>                  Clone for development
  bos ext git clone <url> --name my-ext    Clone with custom name
  bos ext git list                         List Git-sourced extensions

PUBLISHING
  bos ext sign <path>                      Sign extension package
  bos ext publish <path>                   Publish to market

EXAMPLES
  bos ext install data-processor
  bos ext install https://github.com/org/ml-tools --ref v2.0
  bos ext search "data analysis" --tag gpu
  bos ext update all --verbose
```

## Quick Start

### Installing Extensions

#### From Market (Recommended)

```bash
# Search for extensions first
bos ext search "data processing"

# Install by ID
bos ext install data-processor

# Install specific version
bos ext install data-processor --version "1.2.0"

# Install without auto-activation
bos ext install data-processor --no-activate
```

#### From Git Repository

```bash
# Install from main branch
bos ext install https://github.com/user/extension-repo

# Install specific tag or branch
bos ext install https://github.com/user/extension-repo --ref v1.2.0

# Install from a subdirectory (monorepo)
bos ext install https://github.com/user/monorepo --ref main --subdir extensions/my-ext
```

#### From Federation Peer

```bash
# Discover available extensions first
bos ext discover

# Install from specific node
bos ext install federation://node-abc/extension-id

# Install with reputation filter
bos ext discover --min-reputation 0.9
bos ext install federation://trusted-node/extension-id
```

### Managing Extensions

```bash
# List all installed extensions
bos ext list

# Show detailed information
bos ext info my-extension

# Show as JSON for scripting
bos ext info my-extension --json

# Update an extension
bos ext update my-extension

# Update all extensions at once
bos ext update all

# Remove an extension
bos ext remove my-extension

# Activate/deactivate
bos ext activate my-extension
bos ext deactivate my-extension
```

### Searching and Discovery

```bash
# Basic search
bos ext search "machine learning"

# Search with filters
bos ext search "data" --capability processing --capability analysis --tag gpu

# Output as JSON
bos ext search "ml" --json

# Discover from federation peers
bos ext discover

# Filter by capabilities
bos ext discover --capability inference

# Filter by minimum reputation
bos ext discover --min-reputation 0.8
```

## Extension Structure

A valid extension must have this structure:

```
my-extension/
├── manifest.json      # Extension metadata (required)
├── __init__.py        # Extension entry point (required)
├── README.md          # Documentation (recommended)
├── requirements.txt   # Python dependencies (optional)
└── ...                # Extension code
```

### manifest.json

```json
{
  "id": "my-extension",
  "name": "My Extension",
  "version": "1.0.0",
  "description": "What this extension does",
  "author": "Your Name",
  "author_pubkey": "ssh-ed25519 AAAAC3NzaC...",
  "capabilities": ["data-processing", "ml"],
  "tags": ["data", "ml", "analysis"],
  "eu_cost": 10.0,
  "requires_network": false,
  "min_bos_version": "8.0.0",
  "max_bos_version": null,
  "dependencies": [
    {"id": "other-extension", "version": "^1.0.0"}
  ],
  "permissions": ["read:memory", "write:memory"],
  "shareable": true
}
```

#### Manifest Fields Reference

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | ✅ | Unique identifier (kebab-case) |
| `name` | string | ✅ | Human-readable name |
| `version` | string | ✅ | SemVer (e.g., "1.0.0") |
| `description` | string | ✅ | Short description |
| `author` | string | ✅ | Author name |
| `author_pubkey` | string | ❌ | SSH/Ed25519 public key |
| `capabilities` | array | ✅ | Capability tags |
| `tags` | array | ❌ | Search tags |
| `eu_cost` | number | ✅ | Base EU cost per execution |
| `requires_network` | boolean | ❌ | Needs network access |
| `min_bos_version` | string | ❌ | Minimum B-OS version |
| `max_bos_version` | string | ❌ | Maximum B-OS version |
| `dependencies` | array | ❌ | Other extension dependencies |
| `permissions` | array | ❌ | Required permissions |
| `shareable` | boolean | ❌ | Allow federation sharing |

### __init__.py

```python
"""
Extension entry point implementing UnifiedExtension interface.
"""
from organs.D_Execution.organs.extension_interface import UnifiedExtension, AgentCard

class MyExtension(UnifiedExtension):
    extension_id = "my-extension"
    extension_version = "1.0.0"
    extension_tags = ["data-processing", "ml"]
    
    async def on_install(self, ctx):
        """Called when extension is installed."""
        pass
    
    async def on_activate(self, config: dict) -> bool:
        """Called when extension is activated."""
        return True
    
    async def on_uninstall(self):
        """Called when extension is removed."""
        pass
    
    async def execute(self, task: dict, context: dict) -> dict:
        """Main execution entry point."""
        input_data = task.get("input")
        # Process...
        result = {"processed": input_data}
        return {"output": result, "status": "success"}
    
    def describe(self) -> AgentCard:
        """Describe capabilities for the swarm."""
        return AgentCard(
            capabilities=self.extension_tags,
            cost_class="standard",
            mode="active",
            max_eu_budget=100.0
        )
```

## Security

### Extension Verification

All extensions are automatically verified before installation:

```bash
# View security report
bos ext info my-extension

# Check if extension is signed
bos ext info my-extension --security

# Verbose security info
bos --verbose ext install my-extension
```

### Threat Levels

Extensions are classified by threat level (TL0-TL5):

| Level | Name | Criteria | Action |
|-------|------|----------|--------|
| TL0 | Trusted | No findings, signed by level 5 author | Auto-approve |
| TL1 | Low | Minor style issues | Auto-approve |
| TL2 | Moderate | Some warnings | Manual review |
| TL3 | Elevated | Suspicious patterns | Strict review |
| TL4 | High | Dangerous patterns | Reject/block |
| TL5 | Critical | Malicious code | Block + alert |

### Trust Levels

Authors have trust levels (1-5):

| Level | Type | Description |
|-------|------|-------------|
| **5** | Core Team | B-OS core developers |
| **4** | Verified Partner | Vetted organization partners |
| **3** | Community Veteran | Contributors with 10+ quality extensions |
| **2** | Community | New contributors with verified identity |
| **1** | Unverified | Anonymous or new contributors |

```bash
# List trusted authors (admin)
bos admin trust list

# Add trusted author
bos admin trust add author-id --level 3

# Revoke author
bos admin trust revoke author-id
```

## Publishing Extensions

### 1. Prepare Your Extension

```bash
# Validate extension structure
bos ext validate ./my-extension

# Run security self-check
bos ext check ./my-extension

# Test locally
bos ext install ./my-extension --no-activate
bos ext activate my-extension
bos call bos://execution/extension/my-extension/execute --payload '{"input": "test"}'
```

### 2. Sign Your Extension

```bash
# Generate signing key (first time)
bos ext sign --generate-key

# Sign extension
bos ext sign ./my-extension
```

This creates:
- `my-extension.zip` - Packaged extension
- `my-extension.zip.sig` - Ed25519 signature

### 3. Publish to Market

```bash
# Submit to official market
bos ext publish ./my-extension

# Submit to custom market
bos ext publish ./my-extension --market https://market.example.com

# Dry run (validate only)
bos ext publish ./my-extension --dry-run
```

## Git-Based Development

### Cloning for Development

```bash
# Clone extension for development
bos ext git clone https://github.com/user/extension --name my-dev-ext

# Clone specific branch
bos ext git clone https://github.com/user/extension --ref develop --name my-dev-ext

# List cloned extensions
bos ext git list

# List as JSON
bos ext git list --json
```

### Syncing with Upstream

```bash
# Check for updates
bos ext update my-dev-ext --dry-run

# Sync with upstream
bos ext update my-dev-ext

# Or use git directly
cd config/extensions/git_sources/my-dev-ext
git pull origin main
```

### Version Resolution

Extensions support semantic versioning:

```bash
# Install latest compatible version (^1.0.0 allows 1.x.x)
bos ext install ext-name --version "^1.0.0"

# Install latest minor (~1.0.0 allows 1.0.x)
bos ext install ext-name --version "~1.0.0"

# Install specific version
bos ext install ext-name --version "1.2.3"

# Install minimum version
bos ext install ext-name --version ">=1.0.0"

# Install from branch
bos ext install https://github.com/user/ext --ref develop

# Install from commit
bos ext install https://github.com/user/ext --ref abc123
```

## Federation

### Sharing Extensions

Extensions are automatically advertised to federation peers when:

1. Federation is enabled in `config/federation.yaml`
2. Extension is installed and active
3. Extension has `shareable: true` in manifest

```yaml
# config/federation.yaml
federation:
  enabled: true
  local:
    display_name: "my-node"
  # ... other settings
```

### Receiving Extensions

```bash
# Discover available extensions
bos ext discover

# Discover with filters
bos ext discover --capability ml --capability inference

# Install from specific node
bos ext install federation://node-abc/extension-id

# Check node reputation before install
bos federation status
```

## Advanced Topics

### EU Budget Management

```json
{
  "max_eu_budget": 100.0,
  "eu_warning_threshold": 80.0,
  "eu_cost": 10.0
}
```

```bash
# Check EU consumption
bos ext info my-extension

# Show EU stats
bos economy status
```

### Network Restrictions

```json
{
  "requires_network": true,
  "allowed_hosts": ["api.example.com", "api2.example.com"],
  "allowed_ports": [443, 80],
  "blocked_hosts": ["internal.company.com"]
}
```

### Sandbox Configuration

Extensions run in sandboxes with configurable isolation:

```bash
# Container-level isolation (if Docker/Podman available)
bos ext install my-extension --sandbox container

# Process-level isolation (subprocess with rlimits)
bos ext install my-extension --sandbox process

# Basic isolation (Python import isolation only)
bos ext install my-extension --sandbox basic
```

### Dependency Management

```json
{
  "dependencies": [
    {"id": "base-utils", "version": "^1.0.0"},
    {"id": "ml-core", "version": ">=2.0.0"},
    {"id": "data-loader", "version": "~3.1.0"}
  ]
}
```

Dependencies are automatically installed when you install the parent extension.

## Troubleshooting

### Installation Fails

```bash
# Check extension compatibility
bos ext info market-id --json | jq '.min_bos_version'

# Verbose install for debugging
bos --verbose ext install market-id

# Check B-OS version
bos version

# Check if extension exists
bos ext search market-id
```

### Extension Won't Activate

```bash
# Check for errors
bos ext info my-extension

# View logs
bos logs --extension my-extension

# Check daemon status
bos daemon status

# Manual activation with debug
bos --verbose ext activate my-extension

# Check permissions
bos immunity status
```

### Update Issues

```bash
# Check for updates (dry run)
bos ext update my-extension --dry-run

# Force reinstall
bos ext remove my-extension
bos ext install my-extension

# Update with dependencies
bos ext update my-extension --with-deps

# Skip incompatible updates
bos ext update all --skip-incompatible
```

### Federation Issues

```bash
# Check federation status
bos federation status

# Test connectivity to peers
bos federation ping node-id

# Check discovered extensions cache
bos ext discover --json | jq '.[].node_reputation'
```

## CLI Command Reference

### Global Options

```bash
bos --verbose ext install my-ext    # Enable verbose output
bos --version                       # Show CLI version
bos --help                          # Show global help
```

### JSON Output

Most commands support `--json` for scripting:

```bash
bos ext list --json | jq '.[].id'
bos ext info my-ext --json | jq '.capabilities'
bos ext search ml --json | jq '.[].rating'
```

### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Runtime/daemon error |
| 2 | Usage/argument error |

## See Also

- [Extension Development Guide](../35-developer-guides/extension-development.md) - Creating new extensions
- [Migration Guide](../35-developer-guides/plugin-migration.md) - Migrate from BosPlugin/ISynapseWorker
- [Market API Reference](../60-api/market-api.md) - Programmatic market access
- [Security Best Practices](../40-operations/security.md) - Security guidelines
- [Federation Guide](./federation.md) - P2P extension sharing
