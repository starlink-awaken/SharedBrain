## Summary
Please provide a concise description of what changed and why.

## Related Issues
Closes #[Issue Number]

## Architecture Impact

### Ecosystem control plane classification
- [ ] SharedBrain ecosystem control plane
- [ ] Agent OS Runtime Console
- [ ] External substrate / service / registry boundary
- [ ] None of the above
- Classification note:

### Layer(s) impacted
- [ ] Surface
- [ ] Coordination
- [ ] Lifeform
- [ ] Domain
- [ ] Kernel
- [ ] Constitution

### HIVE-CONTINUUM seam(s)
- [ ] Multimodal Surface Mesh
- [ ] Continuity Plane
- [ ] Federation & Collective Cognition Plane
- [ ] Legacy Continuity Subplane
- [ ] N/A

### Canonical contract / truth object touched
- Contract / object:

### Owner domain
- Owner domain:

### Blast radius
- [ ] local
- [ ] device
- [ ] node
- [ ] family
- [ ] cluster

### First runtime slice
Select exactly one:
- [ ] `Multimodal Surface Mesh × Continuity Plane`
- [ ] Not in the first runtime slice
- Slice note:

### `surface != truth` note
- Explain how ingress / UI / MCP / CLI / dashboard / cockpit surfaces remain separate from canonical truth ownership, especially when the first runtime slice is in scope.

## 🧬 SOUL & Runtime Law Check

- [ ] I preserved `organs/D-* -> nucleus/Z-Microkernel -> nucleus/Z-Core -> nucleus/Z-Spore`
- [ ] I did not introduce a new root runtime domain, delete architecture symlinks, or add `sys.path.insert(...)`-style path hacks
- [ ] If I touched surface code, I kept ingress separate from canonical state ownership
- [ ] If I touched continuity / federation / legacy semantics, I documented owner domain and validation impact

## Validation

- [ ] I added or updated tests to cover the change
- [ ] I ran the relevant `pytest` command(s)
- [ ] `ruff check . 2>&1 | grep -v E902` passes
- [ ] `python3 bin/metadata_audit.py --strict` passes
- [ ] I updated relevant docs / navigators / CLI help
- [ ] I ran the relevant `context_compiler --validate` command(s) when editing navigator docs

## Rollout / Risk

- Risk summary:
- Rollback / downgrade path:
- Observability / audit notes:
