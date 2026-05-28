"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Bos Uri Parser ≡ Parser
# 内涵 ≝ {Bos, Uri, Parser}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, BosUriParser)}
# 功能 ⊢ {Bos_Uri, Uri_Parser, Parser_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: interfaces
# status: active
# ---
"""
Secure BOS-URI pattern matcher.

Replaces fnmatch-based resource matching with segment-level matching that:
  - Validates the scheme is exactly ``bos://``
  - Matches each path segment independently (no cross-segment wildcards)
  - Treats ``*`` as a single-segment wildcard only
  - Enforces exact authority matching (no glob in authority)
"""

__all__ = ["BOSPatternMatchError", "parse_bos_pattern", "match_bos_pattern"]


class BOSPatternMatchError(ValueError):
    """Raised when a BOS-URI pattern or target is malformed."""


def parse_bos_pattern(pattern: str) -> tuple[str, list[str]]:
    """
    Parse a BOS-URI pattern into (authority, path_segments).

    Parameters
    ----------
    pattern:
        BOS-URI pattern string, e.g. ``bos://workers/*`` or ``bos://governance/approval/*``.

    Returns
    -------
    tuple[str, list[str]]
        (authority, path_segments).

    Raises
    ------
    BOSPatternMatchError
        If the pattern does not start with ``bos://`` or is otherwise malformed.

    Notes
    -----
    - The authority component is the first path segment (e.g. ``workers``).
    - ``*`` is accepted as a segment-level wildcard.
    - ``**`` (multi-segment glob) is rejected — it would re-introduce the vulnerability.
    """
    if not isinstance(pattern, str) or not pattern.startswith("bos://"):
        raise BOSPatternMatchError(
            f"Invalid BOS-URI pattern scheme — expected 'bos://', got: {pattern!r}"
        )

    path_part = pattern[len("bos://") :]

    if "?" in path_part:
        path_part = path_part.split("?", 1)[0]

    segments = [s for s in path_part.strip("/").split("/") if s]

    if len(segments) < 1:
        raise BOSPatternMatchError(
            f"BOS-URI pattern requires at least an authority segment — got: {pattern!r}"
        )

    for seg in segments:
        if "**" in seg:
            raise BOSPatternMatchError(
                f"Multi-segment wildcard '**' is not allowed in BOS-URI patterns: {pattern!r}"
            )

    authority = segments[0]
    path_segments = segments

    return authority, path_segments


def match_bos_pattern(pattern: str, uri: str) -> bool:
    """
    Securely match a BOS-URI against a BOS-URI pattern.

    Matching rules
    --------------
    1. Both ``pattern`` and ``uri`` must be valid ``bos://`` URIs.
    2. The authority segment must match exactly (no wildcard).
    3. Pattern segments are matched left-to-right against URI segments:
         - ``*`` matches exactly one URI segment.
         - Any other literal segment must match the corresponding URI segment exactly.
    4. If the pattern has fewer segments than the URI, the pattern must end
       with ``*`` for a successful match (trailing wildcard semantics).
    5. If the pattern has more segments than the URI, there is no match.

    This ensures that ``bos://workers/*`` does NOT match ``bos://workers/foo/bar``
    because ``*`` only covers a single segment.

    Parameters
    ----------
    pattern:
        BOS-URI pattern string.
    uri:
        BOS-URI string to test against the pattern.

    Returns
    -------
    bool
        ``True`` if the URI matches the pattern, ``False`` otherwise.

    Raises
    ------
    BOSPatternMatchError
        If either argument is not a valid BOS-URI / BOS-URI pattern.

    Examples
    --------
    >>> match_bos_pattern("bos://workers/*", "bos://workers/foo")
    True
    >>> match_bos_pattern("bos://workers/*", "bos://workers/foo/bar")
    False
    >>> match_bos_pattern("bos://governance/approval/*", "bos://governance/approval/submit")
    True
    >>> match_bos_pattern("bos://workers/*", "bos://admins/foo")
    False
    """
    # Validate the target URI
    if not isinstance(uri, str) or not uri.startswith("bos://"):
        raise BOSPatternMatchError(
            f"Invalid BOS-URI — expected 'bos://', got: {uri!r}"
        )

    # Parse pattern and URI
    _pat_authority, pat_segments = parse_bos_pattern(pattern)

    uri_raw_path = uri[len("bos://") :]
    if "?" in uri_raw_path:
        uri_raw_path = uri_raw_path.split("?", 1)[0]
    uri_segments = [s for s in uri_raw_path.strip("/").split("/") if s]

    if len(uri_segments) < 1:
        raise BOSPatternMatchError(
            f"BOS-URI requires at least an authority segment — got: {uri!r}"
        )

    uri_authority = uri_segments[0]

    # Authority must match exactly
    if _pat_authority != uri_authority:
        return False

    # Segment-level matching
    return _match_segments(pat_segments, uri_segments)


def _match_segments(pat: list[str], uri: list[str]) -> bool:
    """
    Match pattern segments against URI segments.

    Rules:
      - ``*`` matches exactly one URI segment.
      - Literal segments must match exactly.
      - A trailing ``*`` can absorb a variable number of segments only if
        the pattern has exactly one more segment than the URI would need
        the ``*`` to cover — but since ``*`` is single-segment, we enforce
        that the remaining pattern segments map 1:1 after the wildcard.

    The key security property: the pattern ``[*]`` followed by another
    segment requires that the URI have exactly len(pat)-1 segments,
    and the wildcard occupies exactly one position.

    ``bos://workers/*``  → pat=[workers, *]   → uri must have exactly 2 segments
    ``bos://workers/*``  → uri=[workers, foo]  → True (foo absorbs *)
    ``bos://workers/*``  → uri=[workers, foo, bar] → False (bar has no place in pat)
    """
    if not pat:
        return len(uri) == 0

    # Find wildcard index
    try:
        wc_idx = pat.index("*")
    except ValueError:
        # No wildcard — segments must match exactly
        return pat == uri

    # Segments before wildcard must match exactly
    if pat[:wc_idx] != uri[:wc_idx]:
        return False

    # Segments after wildcard
    pat_suffix = pat[wc_idx + 1 :]
    uri_suffix = uri[wc_idx + 1 :]

    # Each remaining literal must match the corresponding URI segment
    if pat_suffix and not uri_suffix:
        return False
    if len(uri_suffix) < len(pat_suffix):
        return False
    if pat_suffix != uri_suffix[: len(pat_suffix)]:
        return False

    # Wildcard consumes exactly one URI segment
    return len(uri) == wc_idx + 1 + len(pat_suffix)
