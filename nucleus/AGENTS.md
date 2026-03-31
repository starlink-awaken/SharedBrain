---
Type: Navigation
Layer: L0
Domain: nucleus
---
# Nucleus Layer - AGENTS Navigation

## Architecture Layer Rules

B-OS follows strict layer isolation rules:

```
Layer Dependencies (NO REVERSE IMPORTS):
┌─────────────────────────────────────────┐
│  L3: User Interface / External APIs     │
├─────────────────────────────────────────┤
│  L2: Organs (D-*)                       │
│     └── Must use Z-Microkernel facades  │
├─────────────────────────────────────────┤
│  L1: Z-Microkernel                      │
│     └── Must use Z-Spore abstractions   │
├─────────────────────────────────────────┤
│  L0: Z-Spore / Z-Core                   │
│     └── Base interfaces (no imports)    │
└─────────────────────────────────────────┘
```

### Import Rules

1. **L0 (Z-Spore)**: 
   - May not import from `nucleus.interfaces` (deprecated location)
   - Must use relative imports within Z-Spore
   - Interfaces are now at `nucleus.Z_Spore.interfaces.*`

2. **L1 (Z-Microkernel)**:
   - Should import via `nucleus.Z_Spore.interfaces.*`
   - Should not import directly from old `nucleus.interfaces`

3. **L2 (Organs)**:
   - Must use Z-Microkernel facades
   - Should not import `nucleus.*` directly
   - Use `bos://` protocol for cross-domain calls

### Interface Migration (Phase 4)

⚠️ **DEPRECATION NOTICE** ⚠️

All interfaces have been moved:
- **OLD**: `from nucleus.interfaces import X`
- **NEW**: `from nucleus.Z_Spore.interfaces import X`

The old import path still works (with deprecation warning) for backward compatibility, but all new code should use the new path.

### Validation

Run architecture validation:
```bash
python bin/validate_layer_isolation.py
```

This will report any layer violations that need to be fixed.

---

## Sub-Directory Navigation

- `Z-Spore/` - L0 Base interfaces and protocols
- `Z-Microkernel/` - L1 Microkernel services
- `Z-Core/` - Core utilities
- `Z-Genesis/` - L0 Genesis/primordial seed
