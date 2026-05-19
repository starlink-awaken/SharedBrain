from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Network Isolation Policy ≡ Module
# 内涵 ≝ {Network, Isolation, Policy}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, NetworkIsolationPolicy)}
# 功能 ⊢ {Network_Isolation, Isolation_Policy, Policy_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

# Allowlist-based network isolation: port and host filtering.
import ipaddress
import re
import threading

from organs.D_Immunity.organs.policies import PolicyResult, PolicyVerdict

# Default BOS ports
_DEFAULT_ALLOWED_PORTS: frozenset[int] = frozenset({7420, 7421, 8080, 443, 80})

_HOSTNAME_RE = re.compile(r"^(?!-)[A-Za-z0-9-]{1,63}(?<!-)(\.[A-Za-z0-9-]{1,63})*$")


class NetworkIsolationPolicy:
    """Allowlist-based port/host filtering.

    Parameters
    ----------
    allowed_hosts : set[str] | None
        If set, only these hostnames / IPs are reachable.
        ``None`` means all hosts allowed (port filtering still applies).
    allowed_ports : set[int] | None
        Allowed destination ports. ``None`` uses BOS defaults.
    allowed_cidrs : list[str] | None
        Allowed CIDR ranges (e.g. ["10.0.0.0/8", "172.16.0.0/12"]).
    """

    def __init__(
        self,
        allowed_hosts: set[str] | None = None,
        allowed_ports: set[int] | None = None,
        allowed_cidrs: list[str] | None = None,
    ) -> None:
        self._allowed_hosts: set[str] | None = (
            {h.lower() for h in allowed_hosts} if allowed_hosts else None
        )
        self._allowed_ports: frozenset[int] = (
            frozenset(allowed_ports) if allowed_ports else _DEFAULT_ALLOWED_PORTS
        )
        self._allowed_networks: list[ipaddress.IPv4Network | ipaddress.IPv6Network] = [
            ipaddress.ip_network(c, strict=False) for c in (allowed_cidrs or [])
        ]
        self._lock = threading.Lock()

    def _host_in_cidrs(self, host: str) -> bool:
        """Check if *host* (as IP) falls within any allowed CIDR."""
        try:
            addr = ipaddress.ip_address(host)
        except ValueError:
            return False
        return any(addr in net for net in self._allowed_networks)

    def evaluate(self, context: dict) -> PolicyResult:
        """Evaluate network access request.

        context keys:
            host : str — destination hostname or IP
            port : int — destination port
        """
        host: str = context.get("host", "")
        port: int = context.get("port", 0)

        with self._lock:
            # Port check
            if port not in self._allowed_ports:
                return PolicyResult(
                    verdict=PolicyVerdict.DENY,
                    policy_name="NetworkIsolationPolicy",
                    reason=f"Port {port} not in allowlist",
                    metadata={"host": host, "port": port},
                )

            # Host check
            if self._allowed_hosts is not None:
                host_lower = host.lower()
                if host_lower not in self._allowed_hosts and not self._host_in_cidrs(host):
                    return PolicyResult(
                        verdict=PolicyVerdict.DENY,
                        policy_name="NetworkIsolationPolicy",
                        reason=f"Host {host!r} not in allowlist",
                        metadata={"host": host, "port": port},
                    )
            elif self._allowed_networks:
                # No host allowlist but CIDR allowlist exists — only IPs in CIDRs pass
                if not self._host_in_cidrs(host):
                    # Hostnames that aren't IPs get denied when CIDR-only mode
                    try:
                        ipaddress.ip_address(host)
                        return PolicyResult(
                            verdict=PolicyVerdict.DENY,
                            policy_name="NetworkIsolationPolicy",
                            reason=f"IP {host} not in any allowed CIDR",
                            metadata={"host": host, "port": port},
                        )
                    except ValueError:
                        pass  # hostnames pass through if no host allowlist

        return PolicyResult(
            verdict=PolicyVerdict.ALLOW,
            policy_name="NetworkIsolationPolicy",
            reason=f"Network access allowed to {host}:{port}",
            metadata={"host": host, "port": port},
        )
