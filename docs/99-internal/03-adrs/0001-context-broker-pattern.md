---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# ADR-0001: Context Broker Pattern for Organ-to-Organ Communication

**Status:** Accepted
**Date:** 2026-03-29

## Context

SharedBrain's organ architecture requires robust, location-transparent communication between distributed components. Direct imports create tight coupling and violate the 7-Chakra layer isolation rules. We needed a unified addressing scheme that decouples producers from consumers.

## Decision

Organ-to-organ communication uses `bos://` URI routing through a central D-Gateway broker:

- **URI Scheme**: `bos://Organ/Domain/path` provides location transparency
- **Broker**: D-Gateway acts as the routing layer, resolving URIs to actual organ instances
- **DHT Federation**: Cross-node communication uses distributed hash table for peer discovery

## Consequences

### Positive
- Loose coupling between organs
- Location transparency enables distributed deployment
- Federation-ready architecture for multi-node setups
- Centralized routing allows monitoring and policy enforcement

### Negative
- Single point of failure in D-Gateway (mitigated by DHT federation)
- Additional network hop adds latency for some calls
- URI resolution adds complexity to debugging

## See Also

- `nucleus/Z-Spore/interfaces/bos_uri.py` - URI parsing and resolution
- `organs/D-Gateway/organs/dht_federation_router.py` - DHT federation routing
