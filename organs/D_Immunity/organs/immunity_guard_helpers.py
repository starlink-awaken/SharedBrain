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
# Immunity Guard Helpers ≡ Module
# 内涵 ≝ {Immunity, Guard, Helpers}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ImmunityGuardHelpers)}
# 功能 ⊢ {Immunity_Guard, Guard_Helpers, Helpers_Init}
# =============================================================================

"""ImmunityGuard standalone helper functions.

---
Type: Module
Status: ACTIVE
Layer: L3
domain: D-Immunity
---

Extracted from immunity_guard.py to reduce its LOC.  Imported back so
``from organs.D_Immunity.organs.immunity_guard import _is_address_allowed``
continues to work unchanged.
"""



def _is_address_allowed(address: object, whitelist_str: str) -> bool:
    """Return ``True`` if *address* matches any entry in *whitelist_str*.

    *whitelist_str* is a comma-separated list of ``host:port`` pairs or CIDR
    blocks (e.g. ``"10.0.0.0/8,api.example.com:443``).

    * ``host:port`` — exact host + port match; port ``*`` matches any port.
    * CIDR (e.g. ``192.168.0.0/16``) — IP range match, port unrestricted.
    * Bare hostname — exact hostname match, port unrestricted.
    * Unix-socket paths (string address) are always allowed.

    Args:
        address: The socket address being connected to.  IPv4/IPv6 addresses
            are represented as ``(host, port)`` tuples; Unix sockets as strings.
        whitelist_str: Raw ``BOS_NETWORK_WHITELIST`` env-var value.

    Returns:
        ``True`` if the address is permitted, ``False`` otherwise.
    """
    import ipaddress as _ipaddress

    if address is None:
        return False

    # Unix-domain sockets (string path) — always allow
    if isinstance(address, str):
        return True

    # Normalise to (host, port)
    if isinstance(address, (tuple, list)) and len(address) >= 2:
        host = str(address[0])
        try:
            port = int(address[1])
        except (TypeError, ValueError):
            port = -1
    else:
        return False

    for entry in whitelist_str.split(","):
        entry = entry.strip()
        if not entry:
            continue

        # CIDR block (contains "/" — must come before host:port split)
        if "/" in entry:
            try:
                network = _ipaddress.ip_network(entry, strict=False)
                ip_obj = _ipaddress.ip_address(host)
                if ip_obj in network:
                    return True
            except ValueError:
                pass  # Malformed CIDR — skip
            continue

        # host:port pair (contains ":")
        if ":" in entry:
            parts = entry.rsplit(":", 1)
            wl_host, wl_port = parts[0].strip(), parts[1].strip()
            host_match = wl_host == host or wl_host == "*"
            port_match = wl_port == "*" or wl_port == str(port)
            if host_match and port_match:
                return True
            continue

        # Bare hostname — port unrestricted
        if entry == host:
            return True

    return False


def _is_loopback_address(address: object) -> bool:
    """Return True when *address* targets the local host.

    Local daemon health probes and CLI self-checks routinely connect to
    127.0.0.1 / ::1. Treating these as unauthorized network activity freezes
    the local agent and makes the runtime self-hostile.
    """
    import ipaddress as _ipaddress

    if address is None:
        return False

    if isinstance(address, (tuple, list)) and len(address) >= 1:
        host = str(address[0]).strip()
    elif isinstance(address, str):
        host = address.strip()
    else:
        return False

    if host in {"localhost", "::1"}:
        return True

    try:
        return _ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def _is_benign_compile_event(args: tuple[Any, ...]) -> bool:
    """Return True for runtime-generated compile events that are known-safe.

    CPython's ``dataclasses`` module synthesizes methods by compiling a helper
    function body that starts with ``def __create_fn__(...)`` and uses the
    synthetic filename ``<string>``. Treating those startup-time events as TL2
    threats pollutes daemon logs without surfacing actionable risk.
    """
    if len(args) < 2:
        return False

    source, filename = args[0], args[1]
    if filename != "<string>":
        return False

    if isinstance(source, bytes):
        return source.startswith(b"def __create_fn__(")
    if isinstance(source, str):
        return source.startswith("def __create_fn__(")
    return False
