# Ecosystem Starter Landing

Use this directory as the shared landing page for the three ecosystem growth surfaces. It is intentionally honest about where each starter really lives:

| Surface | Starter path | Use when | First validation |
|---|---|---|---|
| Plugin | `config/plugins/examples/file_reader/` | You need a local package-style extension with explicit lifecycle control | `bos ext validate ./my-extension` |
| MCP | `demos/examples/ecosystem/mcp_minimal/` | You need a bounded external bridge without making it the only production path | `curl -s http://localhost:7421/health` |
| Federation | `demos/examples/ecosystem/federation_single_node/` | You need operator-controlled topology expansion starting from single-node | `bos health` |

## Choosing a path

1. Start with **Plugin** when you want the simplest local packaging flow.
2. Choose **MCP** for bounded tool/server bridging with an explicit CLI/API/core fallback.
3. Choose **Federation** only when the question is rollout topology and governance approval.
4. Stay on the runtime core path when you do not need ecosystem-specific packaging.

## CLI-first onboarding

If you want a read-only router before opening these starter directories, start with:

- `bos ecosystem recommend --use-case external_bridge`
- `bos ecosystem list`
- `bos ecosystem show <surface>`
- `bos ecosystem doctor --surface mcp`
- `bos ecosystem doctor --surface plugin`

The ecosystem CLI helps you compare growth paths and verify the onboarding contract. It does not make Plugin, MCP, or Federation part of the runtime core default path.

If `bos ecosystem doctor --surface <surface>` passes, the JSON payload returns the **next suggested command** so you can move directly into the guided `show` view for that surface.

If you do not yet know which route to choose, start with `bos ecosystem recommend --use-case external_bridge` (or the matching use-case) before running `show` or `doctor`.

## Related routes

- Human-facing guide: `docs/01-users/03-guides/role-ecosystem-packaging.md`
- Canonical surface manifest: `docs/04-releases/_truth/ecosystem-surface-manifest.json`
- Starter-kit baseline: `docs/04-releases/_truth/ecosystem-starter-kit-baseline.json`
- Operator readiness records: `docs/04-releases/_truth/ecosystem-operator-readiness.json`
- Governance readiness: `docs/03-operations/ecosystem-governance-readiness.md`
- Machine-readable journeys: `docs/04-releases/_truth/ecosystem-supported-journeys.json`

## Notes

- Plugin starter stays in `config/plugins/examples/file_reader/`; it is not duplicated under `demos/examples/ecosystem/`.
- MCP and federation starters remain directory-based assets inside this directory.
- All three surfaces remain ecosystem growth paths, not the runtime core default path.
