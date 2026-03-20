---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Layer: L4
Summary: B-OS REST API versioning policy — semantic versioning, backward compatibility
  guarantees, and deprecation process
Tags:
- api
- versioning
- compatibility
- rest
Authority: docs/AGENTS.md
---

# B-OS API Versioning Policy

**Document version:** 1.0.0
**Applies to:** B-OS REST API (port 7420) and BOS-URI dispatch protocol
**Current API version:** v1
## 2. Semantic Versioning for Breaking Changes

B-OS API versions follow **semantic versioning** principles adapted for REST APIs:

### 2.1 What constitutes a breaking change (requires new API version)

- Removing an endpoint
- Renaming a required request field
- Changing the type of a response field
- Removing a response field that callers may depend on
- Changing the authentication scheme
- Changing the HTTP method of an existing endpoint
- Altering error response format in a backward-incompatible way
- Changing the BOS-URI path structure (`bos://domain/resource/action` segments)

### 2.2 What does NOT constitute a breaking change

- Adding new optional request fields
- Adding new fields to response objects
- Adding new endpoints
- Adding new BOS-URI routes
- Changing internal implementation without altering the contract
- Improving error messages (not the error codes)
- Performance improvements

### 2.3 Version increment rules

| Change type | Version increment | Example |
|-------------|------------------|---------|
| Breaking change to any endpoint | Major API version | `v1` → `v2` |
| New endpoint or optional field | No version change | stays `v1` |
| Bug fix without contract change | No version change | stays `v1` |

There is no "minor" API version — the API version number increments only on
breaking changes. The `bos_version` (from `version.json`) carries the
semantic versioning (MAJOR.MINOR.PATCH) for software releases.
## 4. Checking the API Version

### 4.1 REST version endpoint

```bash
GET /api/version
```

```bash
curl -s http://127.0.0.1:7420/api/version
```

Response schema:

```json
{
  "api_version": "v1",
  "bos_version": "5.5.0",
  "epoch": "Omega",
  "phase": "Federated Sovereignty",
  "last_sync": "2026-02-28T00:00:00Z"
}
```

### 4.2 Health endpoint also reports version

```bash
GET /health
```

```bash
curl -s http://127.0.0.1:7420/health
```

The health response includes the `api_version` field alongside component
statuses.

### 4.3 BOS-URI version query

```bash
./bin/bos call bos://execution/version/current '{}'
```
## 6. BOS-URI Protocol Versioning

The `bos://domain/resource/action` URI scheme is versioned separately from
the REST API. Breaking changes to BOS-URI routing are governed by ADR-006.

For the current v1 scheme:

- Three-segment path: `domain/resource/action` — stable
- Cross-node form: `bos://node-{node_id}/domain/resource/action` — stable
- Payload is always a JSON object — stable

If the URI scheme must change, a new scheme prefix will be introduced
(e.g., `bos2://`) with a transition period before the old scheme is retired.
*Last updated: 2026-01-15 | Maintainer: @Prime | API version: v1*
