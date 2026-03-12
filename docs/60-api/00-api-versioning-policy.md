---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Summary: 'B-OS REST API versioning policy — semantic versioning, backward compatibility guarantees, and deprecation process'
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

---

## 1. Current API Version

The B-OS REST API is currently at **version 1** (`v1`).

All REST endpoints are prefixed with `/api/v1/`. The daemon also exposes
BOS-URI calls via `POST /call` which follow the `bos://domain/resource/action`
routing protocol independently of REST versioning.

Check the running version programmatically:

```bash
# REST version endpoint
curl -s http://127.0.0.1:7420/api/version | python3 -m json.tool
```

Response:

```json
{
  "api_version": "v1",
  "bos_version": "5.4.1",
  "epoch": "Beta",
  "phase": "Immune & Dreaming"
}
```

The `bos_version` reflects the software release (`version.json` at repo root).
The `api_version` reflects the REST contract version — these are versioned
independently.

---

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

---

## 3. Deprecation Notice Period

### 3.1 Policy

Deprecated endpoints or fields remain operational for a minimum of
**2 minor bos_version releases** after the deprecation notice is published.

For example: if an endpoint is deprecated in bos_version `5.4.0`, it will
remain available until at least bos_version `5.6.0` before being removed.

### 3.2 Deprecation signals

When an endpoint or field is deprecated, the following signals are emitted:

**Response header** (added to deprecated endpoints):

```
X-BOS-Deprecated: true
X-BOS-Deprecated-Since: 5.4.0
X-BOS-Removal-Version: 5.6.0
X-BOS-Replacement: /api/v2/execution/intent/digest
```

**Response body addition** (non-breaking — new field in response):

```json
{
  "_deprecation": {
    "deprecated": true,
    "since": "5.4.0",
    "removal_version": "5.6.0",
    "replacement": "bos://execution/intent/digest"
  }
}
```

**Documentation update**: The endpoint's documentation entry is marked
`[DEPRECATED since 5.4.0]` and the replacement is listed.

### 3.3 Emergency deprecations

In cases of security vulnerabilities, an endpoint may be removed with a
shorter notice period (minimum: one patch release). The deprecation notice
will clearly flag `"emergency": true` and the reason.

---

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
  "bos_version": "5.4.1",
  "epoch": "Beta",
  "phase": "Immune & Dreaming",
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

---

## 5. Backward Compatibility Guarantees

### 5.1 Within a major API version (e.g., all of v1)

The following guarantees hold within a single major API version:

| Guarantee | Details |
|-----------|---------|
| Existing endpoints remain callable | No endpoint is removed without deprecation |
| Required fields stay required | A field that is required will not become required in a different format |
| Response field types are stable | An integer field will not become a string field |
| Error codes are stable | HTTP status codes and error `code` strings do not change |
| BOS-URI routing is stable | `bos://domain/resource/action` routing does not change within a major version |

### 5.2 Additive changes (always safe)

These changes can be deployed at any time without a version bump:

- New optional request fields (clients ignoring them continue to work)
- New response fields (clients not reading them continue to work)
- New BOS-URI routes (clients not calling them are unaffected)
- New HTTP endpoints under `/api/v1/`

### 5.3 What is NOT guaranteed

- Internal database schema (SQLite tables may change between `bos_version` releases)
- Internal Python module interfaces (domain organs are internal APIs)
- CLI command flags (the `./bin/bos` CLI evolves independently of the REST API)
- Log formats and log field names

### 5.4 Multi-version coexistence

When a new API version (`v2`) is released, both `v1` and `v2` are served
simultaneously until `v1` reaches its end-of-life date (announced with the
`v2` release). Clients have the full deprecation window to migrate.

```
v1 endpoints:  /api/v1/...   (deprecated, supported until removal date)
v2 endpoints:  /api/v2/...   (current)
```

---

## 6. BOS-URI Protocol Versioning

The `bos://domain/resource/action` URI scheme is versioned separately from
the REST API. Breaking changes to BOS-URI routing are governed by ADR-006.

For the current v1 scheme:

- Three-segment path: `domain/resource/action` — stable
- Cross-node form: `bos://node-{node_id}/domain/resource/action` — stable
- Payload is always a JSON object — stable

If the URI scheme must change, a new scheme prefix will be introduced
(e.g., `bos2://`) with a transition period before the old scheme is retired.

---

## 7. Client Integration Recommendations

Clients integrating with the B-OS API should:

1. **Check the version on startup** — call `GET /api/version` and log the
   `api_version` and `bos_version` your client connected to.

2. **Handle unknown response fields gracefully** — ignore fields you do not
   recognise; new fields will be added without notice.

3. **Watch for `X-BOS-Deprecated` headers** — log a warning if this header
   is present; plan migration before the `X-BOS-Removal-Version`.

4. **Pin the API version in your URL** — always use `/api/v1/` not `/api/`.
   If a future version is released, you retain the choice of when to migrate.

5. **Use BOS-URI for domain calls** — prefer `bos://domain/resource/action`
   over direct endpoint calls for cross-domain operations; these are more
   stable than specific REST paths.

---

*Last updated: 2026-01-15 | Maintainer: @Prime | API version: v1*
