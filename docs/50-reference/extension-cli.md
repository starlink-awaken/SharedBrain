---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Layer: L0
Domain: Reference
Summary: Extension CLI Reference - Complete command reference for bos ext
Tags: [reference, cli, extension, commands]
---

# Extension CLI Reference

Complete reference for the `bos ext` command and subcommands.

## Global Options

These options work with all `bos ext` subcommands:

```bash
bos ext [subcommand] --help          # Show help for subcommand
bos --verbose ext [subcommand]       # Enable verbose output
bos ext [subcommand] --json          # Output as JSON (where supported)
```

## bos ext

Main extension management command.

**Usage:**
```bash
bos ext [-h] {list,info,install,update,remove,search,discover,activate,deactivate,git,publish,sign} ...
```

**Subcommands:**

| Subcommand | Description |
|------------|-------------|
| `list` | List installed extensions |
| `info` | Show extension details |
| `install` | Install from market/Git/federation |
| `update` | Update extension(s) |
| `remove` | Remove extension |
| `search` | Search market |
| `discover` | Discover from federation |
| `activate` | Activate extension |
| `deactivate` | Deactivate extension |
| `git` | Git-based management |
| `publish` | Publish to market |
| `sign` | Sign extension |

---

## bos ext list

List installed extensions.

**Usage:**
```bash
bos ext list [-h] [--json]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-h, --help` | Show help |
| `--json` | Output as JSON |

**Examples:**
```bash
bos ext list                    # Human-readable table
bos ext list --json             # JSON output for scripting
bos ext list --json | jq '.[].id'  # Extract extension IDs
```

**Output Fields:**
- ID
- Name
- Version
- Source (market/git/federation/local)
- State (installed/active/paused/error)
- EU Cost
- Capabilities

---

## bos ext info

Show detailed extension information.

**Usage:**
```bash
bos ext info [-h] [--json] extension_id
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `extension_id` | Extension identifier |

**Options:**

| Option | Description |
|--------|-------------|
| `-h, --help` | Show help |
| `--json` | Output as JSON |

**Examples:**
```bash
bos ext info my-extension               # Show details
bos ext info my-extension --json        # JSON output
bos ext info my-extension --json | jq '.capabilities'  # Get capabilities
```

**Output Fields:**
- id
- name
- version
- description
- author
- source
- source_ref
- state
- install_path
- capabilities
- tags
- eu_cost
- installed_at
- updated_at
- total_invocations
- current_eu_spent

---

## bos ext install

Install an extension from market, Git, or federation.

**Usage:**
```bash
bos ext install [-h] [--version VERSION] [--ref REF] [--no-activate] source
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `source` | Market ID, Git URL, or federation://node/extension |

**Options:**

| Option | Description |
|--------|-------------|
| `-h, --help` | Show help |
| `--version VERSION` | Specific version to install |
| `--ref REF` | Git ref (branch/tag/commit) to checkout |
| `--no-activate` | Don't activate after install |

**Examples:**

```bash
# Install from market
bos ext install data-processor
bos ext install data-processor --version "1.2.0"

# Install from Git
bos ext install https://github.com/user/extension
bos ext install https://github.com/user/extension --ref v2.0.0
bos ext install https://github.com/user/extension --ref develop
bos ext install git@github.com:user/extension.git --ref main

# Install from federation
bos ext install federation://node-123/my-extension

# Install without activation
bos ext install my-extension --no-activate
```

**Source Formats:**

| Format | Example |
|--------|---------|
| Market ID | `my-extension` |
| HTTPS URL | `https://github.com/user/repo` |
| SSH URL | `git@github.com:user/repo.git` |
| Federation | `federation://node-id/extension-id` |

---

## bos ext update

Update an installed extension.

**Usage:**
```bash
bos ext update [-h] extension_id
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `extension_id` | Extension ID or 'all' |

**Options:**

| Option | Description |
|--------|-------------|
| `-h, --help` | Show help |

**Examples:**
```bash
bos ext update my-extension       # Update single extension
bos ext update all                # Update all extensions
```

**Update Behavior:**
- Market extensions: Updates to latest version
- Git extensions: Pulls latest from current branch
- Federation extensions: Re-fetches from source node
- Local extensions: Cannot be updated (error)

---

## bos ext remove

Remove an installed extension.

**Usage:**
```bash
bos ext remove [-h] [--keep-data] extension_id
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `extension_id` | Extension to remove |

**Options:**

| Option | Description |
|--------|-------------|
| `-h, --help` | Show help |
| `--keep-data` | Keep extension data directory |

**Examples:**
```bash
bos ext remove my-extension       # Remove completely
bos ext remove my-extension --keep-data  # Keep data for later
```

---

## bos ext search

Search extensions in the market.

**Usage:**
```bash
bos ext search [-h] [--capability CAPABILITY] [--tag TAG] [--json] query
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `query` | Search query string |

**Options:**

| Option | Description |
|--------|-------------|
| `-h, --help` | Show help |
| `--capability CAPABILITY` | Filter by capability (can specify multiple) |
| `--tag TAG` | Filter by tag (can specify multiple) |
| `--json` | Output as JSON |

**Examples:**
```bash
bos ext search "data processing"           # Basic search
bos ext search ml --capability inference   # Filter by capability
bos ext search "ml" --capability training --capability inference
bos ext search data --tag gpu --tag python # Filter by tags
bos ext search "analysis" --json | jq '.[].rating'  # Get ratings
```

---

## bos ext discover

Discover extensions from federation peers.

**Usage:**
```bash
bos ext discover [-h] [--capability CAPABILITY] [--tag TAG] [--min-reputation MIN_REPUTATION] [--json]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-h, --help` | Show help |
| `--capability CAPABILITY` | Filter by capability |
| `--tag TAG` | Filter by tag |
| `--min-reputation MIN_REPUTATION` | Minimum node reputation (0.0-1.0) |
| `--json` | Output as JSON |

**Examples:**
```bash
bos ext discover                           # Discover all
bos ext discover --min-reputation 0.8      # High reputation only
bos ext discover --capability ml           # ML extensions
bos ext discover --json | jq '.[].node_reputation'  # Get reputations
```

**Prerequisites:**
- Federation must be enabled in `config/federation.yaml`
- At least one peer node must be connected

---

## bos ext activate

Activate an installed extension.

**Usage:**
```bash
bos ext activate [-h] extension_id
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `extension_id` | Extension to activate |

**Options:**

| Option | Description |
|--------|-------------|
| `-h, --help` | Show help |

**Examples:**
```bash
bos ext activate my-extension
```

---

## bos ext deactivate

Deactivate an active extension.

**Usage:**
```bash
bos ext deactivate [-h] extension_id
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `extension_id` | Extension to deactivate |

**Options:**

| Option | Description |
|--------|-------------|
| `-h, --help` | Show help |

**Examples:**
```bash
bos ext deactivate my-extension
```

---

## bos ext git

Git-based extension management.

**Usage:**
```bash
bos ext git [-h] {clone,list} ...
```

**Subcommands:**

| Subcommand | Description |
|------------|-------------|
| `clone` | Clone extension from Git |
| `list` | List Git-sourced extensions |

### bos ext git clone

Clone extension from Git repository.

**Usage:**
```bash
bos ext git clone [-h] [--ref REF] [--subdir SUBDIR] [--name NAME] url
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `url` | Git repository URL |

**Options:**

| Option | Description |
|--------|-------------|
| `-h, --help` | Show help |
| `--ref REF` | Git ref to checkout (default: main) |
| `--subdir SUBDIR` | Subdirectory within repo |
| `--name NAME` | Local name for the extension |

**Examples:**
```bash
bos ext git clone https://github.com/user/extension
bos ext git clone https://github.com/user/extension --ref v1.0.0
bos ext git clone https://github.com/user/extension --name my-dev-copy
bos ext git clone https://github.com/user/monorepo --subdir extensions/my-ext
```

### bos ext git list

List Git-sourced extensions.

**Usage:**
```bash
bos ext git list [-h] [--json]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-h, --help` | Show help |
| `--json` | Output as JSON |

---

## bos ext publish

Publish extension to market.

**Usage:**
```bash
bos ext publish [-h] [--market MARKET] [--dry-run] [path]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `path` | Extension directory (default: .) |

**Options:**

| Option | Description |
|--------|-------------|
| `-h, --help` | Show help |
| `--market MARKET` | Market URL |
| `--dry-run` | Validate only, don't publish |

**Examples:**
```bash
bos ext publish                          # Publish current directory
bos ext publish ./my-extension           # Publish specific path
bos ext publish --dry-run                # Validate only
bos ext publish --market https://market.example.com
```

**Prerequisites:**
- Extension must be signed
- Valid manifest.json required
- Author must have publishing permissions

---

## bos ext sign

Sign extension package.

**Usage:**
```bash
bos ext sign [-h] [--generate-key] [path]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `path` | Extension directory (default: .) |

**Options:**

| Option | Description |
|--------|-------------|
| `-h, --help` | Show help |
| `--generate-key` | Generate new signing key |

**Examples:**
```bash
bos ext sign --generate-key              # Generate key first time
bos ext sign                             # Sign current directory
bos ext sign ./my-extension              # Sign specific path
```

**Output:**
- Creates `extension.zip` - packaged extension
- Creates `extension.zip.sig` - Ed25519 signature

---

## Exit Codes

All `bos ext` commands return these exit codes:

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Runtime error (daemon unavailable, extension not found, etc.) |
| 2 | Usage error (invalid arguments, missing parameters) |

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `BOS_MARKET_URL` | Default market URL |
| `BOS_MARKET_API_KEY` | API key for market authentication |
| `BOS_EXTENSIONS_DIR` | Extensions directory path |
| `BOS_VERBOSE` | Enable verbose output |

---

## Examples

### Complete Workflow

```bash
# 1. Search for extension
bos ext search "data processing"

# 2. Get details
bos ext info data-processor

# 3. Install
bos ext install data-processor

# 4. Check status
bos ext list

# 5. Update later
bos ext update data-processor

# 6. Remove when done
bos ext remove data-processor
```

### Development Workflow

```bash
# 1. Clone for development
bos ext git clone https://github.com/user/my-ext --name my-dev

# 2. Make changes...

# 3. Validate
bos ext validate ./my-dev

# 4. Sign
bos ext sign ./my-dev

# 5. Test install
bos ext install ./my-dev.zip --no-activate

# 6. Publish
bos ext publish ./my-dev
```

### Federation Workflow

```bash
# 1. Check federation status
bos federation status

# 2. Discover extensions
bos ext discover --min-reputation 0.8

# 3. Install from trusted node
bos ext install federation://trusted-node/extension-id

# 4. Share your extensions (set shareable: true in manifest)
```

---

## See Also

- [Extension User Guide](../30-user-guides/extension-framework-guide.md)
- [Migration Guide](plugin-migration.md)
- [Market API Reference](../60-api/market-api.md)
