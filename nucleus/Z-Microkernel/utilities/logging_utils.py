from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L0-L2
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for nucleus/Z-Microkernel/shared/logging_utils.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Logging Utils ≡ Module
# 内涵 ≝ {Logging, Utils}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, LoggingUtils)}
# 功能 ⊢ {Logging_Utils, Init_Logging, Validate_Utils}
# =============================================================================


"""
Logging utilities - Standardized logger setup.
"""
import logging
import sys


def setup_logger(
    name: str,
    level: int = logging.INFO,
    format_string: str | None = None,
) -> logging.Logger:
    """
    Create and configure a logger with standard settings.

    Args:
        name: Logger name (usually __name__)
        level: Logging level
        format_string: Custom format string

    Returns:
        Configured logger
    """
    if format_string is None:
        format_string = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"

    logger = logging.getLogger(name)

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(format_string))
        logger.addHandler(handler)

    logger.setLevel(level)
    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger with default configuration.

    Args:
        name: Logger name

    Returns:
        Logger instance
    """
    return logging.getLogger(name)
