---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# D_KnowledgeIntegration API Reference

**Version**: 1.0.0
**Last Updated**: 2026-03-18

---

## 1. Knowledge Query API

### 1.1 Semantic Search

```http
POST /api/v1/query/semantic
Content-Type: application/json

{
    "query_text": "machine learning best practices",
    "limit": 10,
    "min_quality": 0.6,
    "time_window_hours": 168
}
```

**Response**:
```json
{
    "triples": [
        {
            "subject": "entity1",
            "predicate": "dct_title",
            "object": "ML Best Practices",
            "metadata": {
                "source": "harvest",
                "quality_score": 0.85
            }
        }
    ],
    "total_count": 1,
    "query_time_ms": 45.2
}
```

### 1.2 Triple Query

```http
POST /api/v1/query/triple
Content-Type: application/json

{
    "subject": "machine_learning",
    "predicate": "dct_description",
    "limit": 10
}
```

### 1.3 Subject Query

```http
POST /api/v1/query/subject
Content-Type: application/json

{
    "subject": "neural_network",
    "max_depth": 2,
    "direction": "forward"
}
```

---

## 2. Freshness Management API

### 2.1 Check Freshness

```http
GET /api/v1/freshness/check?subject=entity1&category=default
```

**Response**:
```json
{
    "is_fresh": true,
    "harvested_at": "2026-03-18T10:00:00Z",
    "freshness_score": 0.95
}
```

### 2.2 Get Freshness Stats

```http
GET /api/v1/freshness/stats
```

**Response**:
```json
{
    "total_items": 1000,
    "fresh_items": 850,
    "stale_items": 150,
    "categories": {
        "default": 500,
        "news": 200,
        "documentation": 300
    }
}
```

### 2.3 Cleanup Stale Knowledge

```http
POST /api/v1/freshness/cleanup
Content-Type: application/json

{
    "threshold_days": 30,
    "dry_run": false
}
```

---

## 3. Context Injection API

### 3.1 Generate Enhanced Prompt

```http
POST /api/v1/context/inject
Content-Type: application/json

{
    "persona": "senior_engineer",
    "task_msg": {
        "task": "Implement new feature",
        "context": {}
    },
    "workspace_path": "/workspace/project",
    "knowledge_query": "python async best practices"
}
```

**Response**:
```json
{
    "prompt": "## Persona\n...\n\n[EXTERNAL KNOWLEDGE BASE]\n- entity1: 标题 = ML Best Practices\n...\n---\n\n## Task\nImplement new feature\n..."
}
```

### 3.2 Prepare Environment

```http
POST /api/v1/context/environment
Content-Type: application/json

{
    "persona": "senior_engineer",
    "workspace_path": "/workspace/project",
    "knowledge_query": "python async"
}
```

---

## 4. Pattern Extraction API

### 4.1 Extract Patterns

```http
POST /api/v1/patterns/extract
Content-Type: application/json

{
    "domain": "software_engineering",
    "time_window": {
        "start": "2026-01-01T00:00:00Z",
        "end": "2026-03-18T00:00:00Z"
    },
    "min_confidence": 0.7,
    "min_frequency": 3
}
```

**Response**:
```json
{
    "patterns": [
        {
            "pattern_id": "pattern_001",
            "pattern_type": "SUCCESS",
            "confidence": 0.85,
            "frequency": 10,
            "extracted_at": "2026-03-18T12:00:00Z"
        }
    ],
    "total_count": 5
}
```

### 4.2 Validate Pattern

```http
POST /api/v1/patterns/validate
Content-Type: application/json

{
    "pattern_id": "pattern_001",
    "test_data": [
        ["entity1", "dct_title", "Test"],
        ["entity2", "dct_title", "Test2"]
    ]
}
```

### 4.3 List Patterns

```http
GET /api/v1/patterns?pattern_type=SUCCESS&domain=software_engineering&limit=10&offset=0
```

---

## 5. Optimization API

### 5.1 Generate Proposals

```http
POST /api/v1/optimization/proposals
Content-Type: application/json

{
    "target_component": "D_Harvest",
    "patterns": ["pattern_001", "pattern_002"]
}
```

**Response**:
```json
{
    "proposals": [
        {
            "proposal_id": "proposal_001",
            "target_component": "D_Harvest",
            "optimization_type": "config",
            "current_behavior": {"max_retries": 3},
            "proposed_behavior": {"max_retries": 5},
            "confidence": 0.75,
            "risk_level": "low"
        }
    ]
}
```

### 5.2 Evaluate Impact

```http
POST /api/v1/optimization/impact
Content-Type: application/json

{
    "proposal_id": "proposal_001"
}
```

### 5.3 Assess Risk

```http
POST /api/v1/optimization/risk
Content-Type: application/json

{
    "proposal_id": "proposal_001"
}
```

---

## 6. ADR API

### 6.1 Generate ADR

```http
POST /api/v1/adr/generate
Content-Type: application/json

{
    "proposal_id": "proposal_001"
}
```

**Response**:
```json
{
    "adr": {
        "adr_id": "ADR-2026-001",
        "title": "Increase D_Harvest max_retries from 3 to 5",
        "status": "draft",
        "context": "Based on pattern analysis...",
        "decision": "Increase max_retries configuration",
        "consequences": "May increase API call latency",
        "confidence": 0.75,
        "created_at": "2026-03-18T12:00:00Z"
    }
}
```

### 6.2 Submit for Review

```http
POST /api/v1/adr/submit
Content-Type: application/json

{
    "adr_id": "ADR-2026-001"
}
```

### 6.3 Apply ADR

```http
POST /api/v1/adr/apply
Content-Type: application/json

{
    "adr_id": "ADR-2026-001"
}
```

### 6.4 List ADRs

```http
GET /api/v1/adr?status=draft&limit=10&offset=0
```

---

## 7. Health and Status API

### 7.1 Health Check

```http
GET /api/v1/health
```

**Response**:
```json
{
    "status": "healthy",
    "version": "1.0.0",
    "components": {
        "knowledge_query": "healthy",
        "freshness_manager": "healthy",
        "pattern_extractor": "healthy",
        "behavior_optimizer": "healthy",
        "adr_generator": "healthy"
    }
}
```

### 7.2 Metrics

```http
GET /api/v1/metrics
```

---

## 8. Error Responses

### 8.1 Standard Error Format

```json
{
    "error": {
        "code": "VALIDATION_ERROR",
        "message": "Invalid query parameters",
        "details": {
            "field": "query_text",
            "reason": "must not be empty"
        }
    }
}
```

### 8.2 Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| VALIDATION_ERROR | 400 | Request validation failed |
| NOT_FOUND | 404 | Resource not found |
| UNAUTHORIZED | 401 | Authentication required |
| FORBIDDEN | 403 | Permission denied |
| INTERNAL_ERROR | 500 | Internal server error |
| SERVICE_UNAVAILABLE | 503 | Service temporarily unavailable |

---

## 9. Rate Limiting

API requests are rate limited to:
- **Standard**: 100 requests/minute
- **Query endpoints**: 1000 requests/minute

Rate limit headers:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1609459200
```
