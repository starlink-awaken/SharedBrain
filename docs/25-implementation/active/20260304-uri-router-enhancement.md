---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 20260304-uri-router-enhancement.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# URIRouter Enhancement

## Overview
This enhancement implements the performance monitoring and fast path features for the URIRouter as outlined in the architecture evolution plan.

## Features Added
- Performance metrics collection (resolve time, hit rates, etc.)
- Fast path caching for frequently accessed URIs
- Hotspot identification and automatic fast path promotion
- Comprehensive status reporting

## Performance Improvements
- Fast path cache provides O(1) lookup for popular routes
- Automatic promotion of hotspots to fast path
- Detailed metrics for performance analysis

## Usage
```python
from nucleus.Z-Microkernel.organs.uri_router import Router

# The global Router instance is already available

# Register a route with fast path optimization
def my_handler(uri, params=None):
    return {"message": "Hello"}

Router.register("tool", "my-tool", my_handler)

# Resolve a URI
try:
    handler = Router.resolve("bos://tool/my-tool")
    if handler:
        result = handler("bos://tool/my-tool", {"param": "value"})
        print(result)
except (ValueError, KeyError) as e:
    print(f"Error resolving URI: {e}")

# Get performance metrics
metrics = Router.get_metrics()
print(metrics)

# Get cache statistics
cache_stats = Router.get_route_cache_stats()
print(cache_stats)
```

## Metrics Collected
- `uri_router_resolve_total`: Total number of URI resolves
- `uri_router_resolve_success_total`: Total number of successful URI resolves
- `uri_router_resolve_error_total`: Total number of failed URI resolves
- `uri_router_register_total`: Total number of route registrations
- `uri_router_unregister_total`: Total number of route unregistrations
- `uri_router_active_routes`: Number of currently active routes
- `uri_router_cache_hits_total`: Number of cache hits
- `uri_router_cache_misses_total`: Number of cache misses
- `uri_router_resolve_duration_ms`: URI resolve duration in milliseconds
