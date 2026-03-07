---
Type: Document
Status: ACTIVE
Authority: config/AGENTS.md
---
# Configuration Directory

This directory contains all configuration files for SharedBrain B-OS.

## Structure

```
config/
├── templates/      # Configuration templates (version controlled)
├── env/            # Environment-specific configs (NOT version controlled)
└── schemas/        # Configuration validation schemas
```

## Usage

### Templates
Configuration templates are version controlled and serve as the base for environment-specific configs.

### Environment Configs
Environment-specific configurations should be created from templates:
```bash
cp config/templates/app.yaml.template config/env/development.yaml
```

### Schemas
JSON schemas for validating configuration files.

## Best Practices

1. Never commit environment-specific configs to version control
2. Always use templates as the starting point
3. Validate configs against schemas before deployment
4. Document all configuration options in templates

---
**Maintainer**: DevOps Team
