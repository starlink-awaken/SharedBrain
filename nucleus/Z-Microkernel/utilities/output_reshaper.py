"""
---
Type: Core Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: "[!!] TOKEN_AWARE_OUTPUT_RESHAPING_WITH_LLM_FALLBACK"
Summary: "OutputReshaper — The output reshaping system of the microkernel"
Tags:
- output
- compression
- token
- llm
- truncation
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Output Reshaper ≡ Module
# 内涵 ≝ {Output, Reshaper}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, OutputReshaper)}
# 功能 ⊢ {Output_Reshaper, Init_Output, Validate_Reshaper}
# =============================================================================
# 🔄 OutputReshaper - The output reshaping system
# Purpose: Intelligent compression and truncation of long outputs, optimizing token usage
import concurrent.futures
import logging
import os
import re
import sys
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

_log = logging.getLogger(__name__)
if "BOS_ROOT" in os.environ:
    pass

# Import Interface
if "BOS_ROOT" in os.environ:
    _bos_root = os.environ.get("BOS_ROOT", "")
    if _bos_root:
        sys.path.insert(0, _bos_root)
else:
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../")))

from nucleus.interfaces import IOrgan

_log = logging.getLogger(__name__)


# =============================================================================
# Constants
# =============================================================================

TOKEN_THRESHOLD = 2000  # Token threshold, below this we pass through
TRUNCATE_THRESHOLD = 5000  # Truncate threshold, above this we use smart truncation
MAX_OUTPUT_TOKENS = 500  # Max output tokens after LLM compression
LLM_TIMEOUT = 0.5  # 500ms = 0.5s

ERROR_KEYWORDS = ["error", "exception", "failed", "failure", "traceback", "fatal", "panic"]


# =============================================================================
# Enums and Data Classes
# =============================================================================


class Strategy(Enum):
    """Output reshaping strategy enum"""

    PASSTHROUGH = "passthrough"  # Pass through directly
    LLM_COMPRESSION = "llm_compression"  # LLM intelligent compression
    SMART_TRUNCATE = "smart_truncate"  # Intelligent truncation


@dataclass
class ReshapeResult:
    """Reshape result data class"""

    compressed_output: str  # Compressed output
    strategy_used: Strategy  # Used strategy
    confidence: float  # Compression confidence (0.0 - 1.0)
    original_tokens: int = 0  # Original token count
    compressed_tokens: int = 0  # Compressed token count
    metadata: dict[str, Any] = field(default_factory=dict)  # Additional metadata


@dataclass
class PerformanceMetrics:
    """Performance metrics data class"""

    total_calls: int = 0
    passthrough_count: int = 0
    llm_compression_count: int = 0
    smart_truncate_count: int = 0
    llm_timeout_count: int = 0
    llm_fallback_count: int = 0
    total_processing_time_ms: float = 0.0
    avg_processing_time_ms: float = 0.0


# =============================================================================
# Helper Functions
# =============================================================================


def estimate_tokens(text: str, method: str = "approximation") -> int:
    """
    Estimate token count for text

    Args:
        text: Text to estimate
        method: Estimation method ("approximation" | "character" | "word")

    Returns:
        Estimated token count

    Note:
        - approximation: Use empirical formula (Chinese 1 char ≈ 1 token, English 4 chars ≈ 1 token)
        - character: Simple character count/4
        - word: Word count*1.3
    """
    if not text:
        return 0

    if method == "character":
        return len(text) // 4

    if method == "word":
        words = len(text.split())
        return int(words * 1.3)

    # approximation (default) - more accurate Chinese-English mixed estimation
    # Chinese, Japanese, Korean characters
    cjk_chars = len(re.findall(r"[\u4e00-\u9fff\u3040-\u309f\u30a0-\u30ff\uac00-\ud7af]", text))
    # English words
    english_words = len(re.findall(r"[a-zA-Z]+", text))
    # Other characters (punctuation, numbers, etc.)
    other_chars = len(text) - cjk_chars - sum(len(w) for w in re.findall(r"[a-zA-Z]+", text))

    # CJK chars ≈ 1 token, English words ≈ 1.3 tokens, others ≈ 0.25 token/char
    estimated = cjk_chars + int(english_words * 1.3) + (other_chars // 4)

    return max(1, estimated)


# =============================================================================
# Main Class Implementation
# =============================================================================


class OutputReshaper(IOrgan):
    """
    Output reshaper - Intelligent compression and truncation of long outputs

    Automatically select optimal strategy based on output length:
    1. PASSTHROUGH: Short output pass through directly (< TOKEN_THRESHOLD)
    2. LLM_COMPRESSION: Medium output use LLM compression (TOKEN_THRESHOLD ~ TRUNCATE_THRESHOLD)
    3. SMART_TRUNCATE: Very long output intelligent truncation (> TRUNCATE_THRESHOLD)

    LLM compression supports timeout and automatic downgrade to intelligent truncation
    """

    def __init__(
        self,
        llm_provider: Callable[[str], str] | None = None,
        token_threshold: int = TOKEN_THRESHOLD,
        truncate_threshold: int = TRUNCATE_THRESHOLD,
        max_output_tokens: int = MAX_OUTPUT_TOKENS,
        llm_timeout: float = LLM_TIMEOUT,
        enable_metrics: bool = True,
    ):
        """
        Initialize output reshaper

        Args:
            llm_provider: LLM call function, takes prompt and returns compressed result
            token_threshold: Pass-through threshold (don't process below this)
            truncate_threshold: Truncate threshold (directly use intelligent truncation above this)
            max_output_tokens: Max token count after LLM compression
            llm_timeout: LLM call timeout (seconds)
            enable_metrics: Enable performance monitoring
        """
        self.metadata_path = "nucleus/Z-Microkernel/core/output_reshaper.py"
        self.organ_name = "OutputReshaper"
        self.organ_id = f"OR-{id(self):x}"
        self.status = "INITIALIZING"

        # Configuration parameters
        self.llm_provider = llm_provider
        self.token_threshold = token_threshold
        self.truncate_threshold = truncate_threshold
        self.max_output_tokens = max_output_tokens
        self.llm_timeout = llm_timeout
        self.enable_metrics = enable_metrics

        # Performance monitoring
        self._metrics = PerformanceMetrics()
        self._metrics_lock = threading.Lock()

        # Runtime state
        self._initialized = False

        # Default LLM prompt template
        self._compression_prompt_template = (
            "Please compress the following output content, keeping key information "
            "and removing redundant details. Return the compressed content directly "
            "without adding explanations.\n\nContent:\n\n{content}\n\n"
            "Compressed result (no more than {max_tokens} tokens):"
        )

        # Initialization complete
        self.status = "ACTIVE"
        self._initialized = True

    # -------------------------------------------------------------------------
    # IOrgan interface implementation
    # -------------------------------------------------------------------------

    def initialize(self) -> None:
        """Initialize organ"""
        self.status = "ACTIVE"
        self._initialized = True

    def shutdown(self) -> None:
        """Shutdown organ"""
        self.status = "SHUTDOWN"
        self._initialized = False

    # -------------------------------------------------------------------------
    # Core function methods
    # -------------------------------------------------------------------------

    def reshape(
        self,
        output: str,
        context: dict[str, Any] | None = None,
        force_strategy: Strategy | None = None,
    ) -> ReshapeResult:
        """
        Main entry method - reshape output

        Args:
            output: Original output content
            context: Context information (used for LLM compression to provide additional background)
            force_strategy: Force use of specified strategy (auto-select by default)

        Returns:
            ReshapeResult: Reshape result
        """
        start_time = time.time()
        context = context or {}

        # Estimate original token count
        original_tokens = estimate_tokens(output)

        # Determine strategy
        if force_strategy:
            strategy = force_strategy
        else:
            strategy = self._select_strategy(output, original_tokens)

        # Execute corresponding strategy
        try:
            if strategy == Strategy.PASSTHROUGH:
                result = self._passthrough(output, original_tokens)
            elif strategy == Strategy.LLM_COMPRESSION:
                result = self._compress_with_llm(output, context, original_tokens)
            else:  # SMART_TRUNCATE
                result = self._smart_truncate(output, original_tokens)
        except Exception as e:  # noqa: BLE001
            # Any exception downgrades to intelligent truncation
            result = self._fallback_to_truncate(output, original_tokens, str(e))

        # Calculate processing time
        processing_time = (time.time() - start_time) * 1000  # ms

        # Update performance metrics
        if self.enable_metrics:
            self._update_metrics(strategy, processing_time)

        # Add processing time to metadata
        result.metadata["processing_time_ms"] = round(processing_time, 2)
        result.metadata["original_tokens"] = original_tokens

        return result

    def _select_strategy(self, output: str, token_count: int) -> Strategy:
        """Select optimal strategy based on token count"""
        if token_count < self.token_threshold:
            return Strategy.PASSTHROUGH
        elif token_count < self.truncate_threshold and self.llm_provider:
            return Strategy.LLM_COMPRESSION
        else:
            return Strategy.SMART_TRUNCATE

    def _passthrough(self, output: str, original_tokens: int) -> ReshapeResult:
        """Pass through strategy"""
        return ReshapeResult(
            compressed_output=output,
            strategy_used=Strategy.PASSTHROUGH,
            confidence=1.0,
            original_tokens=original_tokens,
            compressed_tokens=original_tokens,
            metadata={"reason": "token_count_below_threshold"},
        )

    def _compress_with_llm(
        self,
        output: str,
        context: dict[str, Any],
        original_tokens: int,
    ) -> ReshapeResult:
        """
        Use LLM to compress output (with timeout control)

        Args:
            output: Original output
            context: Context information
            original_tokens: Original token count

        Returns:
            ReshapeResult: Compression result
        """
        if not self.llm_provider:
            # No LLM provider, downgrade to intelligent truncation
            return self._fallback_to_truncate(output, original_tokens, "LLM provider not available")

        # Build prompt
        prompt = self._build_compression_prompt(output, context)

        # Execute LLM call with timeout
        try:
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(self.llm_provider, prompt)
                compressed = future.result(timeout=self.llm_timeout)
        except concurrent.futures.TimeoutError:
            # LLM timeout, downgrade to intelligent truncation
            if self.enable_metrics:
                with self._metrics_lock:
                    self._metrics.llm_timeout_count += 1
            return self._fallback_to_truncate(output, original_tokens, "LLM timeout")
        except Exception as e:  # noqa: BLE001
            # LLM call exception, downgrade to intelligent truncation
            return self._fallback_to_truncate(output, original_tokens, str(e))

        # Verify compression result
        compressed_tokens = estimate_tokens(compressed)

        # If compression results in more tokens, use original content
        if compressed_tokens >= original_tokens:
            return ReshapeResult(
                compressed_output=output,
                strategy_used=Strategy.LLM_COMPRESSION,
                confidence=0.5,
                original_tokens=original_tokens,
                compressed_tokens=original_tokens,
                metadata={"warning": "compression_ineffective", "fallback": True},
            )

        # Calculate compression confidence (based on compression ratio)
        compression_ratio = 1 - (compressed_tokens / original_tokens)
        confidence = min(1.0, 0.5 + compression_ratio * 0.5)

        return ReshapeResult(
            compressed_output=compressed,
            strategy_used=Strategy.LLM_COMPRESSION,
            confidence=confidence,
            original_tokens=original_tokens,
            compressed_tokens=compressed_tokens,
            metadata={"compression_ratio": round(compression_ratio, 2)},
        )

    def _smart_truncate(self, output: str, original_tokens: int) -> ReshapeResult:
        """
        Intelligent truncation strategy

        Strategy:
        1. Keep first 10% and last 20% of lines
        2. Extract lines containing error/exception/failed keywords
        3. Add [SUGGESTION] prompt
        """
        lines = output.split("\n")
        total_lines = len(lines)

        if total_lines <= 10:
            # Too few lines — fall back to character-based truncation if text is long enough.
            # Without this, a 10000-char single-line string would be returned unchanged,
            # causing `len(result) < len(original)` assertions to fail.
            MAX_CHARS = 8000  # keep well below any reasonable limit
            if len(output) <= MAX_CHARS:
                return ReshapeResult(
                    compressed_output=output,
                    strategy_used=Strategy.SMART_TRUNCATE,
                    confidence=0.9,
                    original_tokens=original_tokens,
                    compressed_tokens=original_tokens,
                    metadata={"reason": "too_few_lines", "total_lines": total_lines},
                )
            # Character-based truncation: keep first 60% + last 20% with a separator
            head_chars = int(MAX_CHARS * 0.6)
            tail_chars = int(MAX_CHARS * 0.2)
            truncated = (
                output[:head_chars]
                + "\n... [TRUNCATED] ...\n"
                + output[-tail_chars:]
            )
            compressed_tokens = estimate_tokens(truncated)
            return ReshapeResult(
                compressed_output=truncated,
                strategy_used=Strategy.SMART_TRUNCATE,
                confidence=0.7,
                original_tokens=original_tokens,
                compressed_tokens=compressed_tokens,
                metadata={"reason": "too_few_lines_char_truncated", "total_lines": total_lines},
            )

        # Calculate number of lines to keep
        head_lines = max(1, total_lines // 10)  # First 10%
        tail_lines = max(1, total_lines // 5)  # Last 20%

        # Keep head and tail
        head = lines[:head_lines]
        tail = lines[-tail_lines:]

        # Extract lines with error keywords
        error_lines = []
        for i, line in enumerate(lines):
            lower_line = line.lower()
            if any(keyword in lower_line for keyword in ERROR_KEYWORDS):
                error_lines.append(f"[Line {i+1}] {line}")

        # Build result
        result_parts = [
            "[OUTPUT TRUNCATED - Showing head, error lines, and tail]",
            f"[Original: {total_lines} lines, ~{original_tokens} tokens]",
            "",
            "=== HEAD (first 10%) ===",
            *head,
        ]

        # Add error lines if any
        if error_lines:
            result_parts.extend(
                [
                    "",
                    "=== ERROR LINES ===",
                    *error_lines[:20],  # Max 20 error lines
                ]
            )

        result_parts.extend(
            [
                "",
                "=== TAIL (last 20%) ===",
                *tail,
                "",
                "[SUGGESTION] Output was truncated due to length. "
                "If you need complete output, consider using pagination or filtering.",
            ]
        )

        compressed_output = "\n".join(result_parts)
        compressed_tokens = estimate_tokens(compressed_output)

        # Calculate confidence (based on retained information integrity)
        confidence = 0.7 if error_lines else 0.6

        return ReshapeResult(
            compressed_output=compressed_output,
            strategy_used=Strategy.SMART_TRUNCATE,
            confidence=confidence,
            original_tokens=original_tokens,
            compressed_tokens=compressed_tokens,
            metadata={
                "total_lines": total_lines,
                "head_lines": head_lines,
                "tail_lines": tail_lines,
                "error_lines_found": len(error_lines),
            },
        )

    def _fallback_to_truncate(
        self,
        output: str,
        original_tokens: int,
        reason: str,
    ) -> ReshapeResult:
        """Downgrade to intelligent truncation"""
        if self.enable_metrics:
            with self._metrics_lock:
                self._metrics.llm_fallback_count += 1

        result = self._smart_truncate(output, original_tokens)
        result.metadata["fallback_reason"] = reason
        result.metadata["original_strategy"] = Strategy.LLM_COMPRESSION.value
        return result

    def _build_compression_prompt(self, output: str, context: dict[str, Any]) -> str:
        """Build LLM compression prompt"""
        # If output is too long, first roughly truncate before sending to LLM
        max_input_chars = self.max_output_tokens * 4  # Estimate
        if len(output) > max_input_chars:
            output = output[:max_input_chars] + "\n... [truncated for LLM input]"

        # Add context information if any
        context_str = ""
        if context.get("task_type"):
            context_str = f"Task type: {context['task_type']}\n"
        if context.get("user_intent"):
            context_str += f"User intent: {context['user_intent']}\n"

        prompt = self._compression_prompt_template.format(
            content=output,
            max_tokens=self.max_output_tokens,
        )

        if context_str:
            prompt = f"Context:\n{context_str}\n{prompt}"

        return prompt

    # -------------------------------------------------------------------------
    # Performance monitoring interface
    # -------------------------------------------------------------------------

    def _update_metrics(self, strategy: Strategy, processing_time_ms: float) -> None:
        """Update performance metrics"""
        with self._metrics_lock:
            self._metrics.total_calls += 1
            self._metrics.total_processing_time_ms += processing_time_ms

            if strategy == Strategy.PASSTHROUGH:
                self._metrics.passthrough_count += 1
            elif strategy == Strategy.LLM_COMPRESSION:
                self._metrics.llm_compression_count += 1
            else:  # SMART_TRUNCATE
                self._metrics.smart_truncate_count += 1

            # Update average processing time
            if self._metrics.total_calls > 0:
                self._metrics.avg_processing_time_ms = round(
                    self._metrics.total_processing_time_ms / self._metrics.total_calls, 2
                )

    def get_metrics(self) -> dict[str, Any]:
        """Get performance metrics"""
        with self._metrics_lock:
            total = self._metrics.total_calls
            return {
                "total_calls": total,
                "passthrough_count": self._metrics.passthrough_count,
                "passthrough_ratio": (
                    round(self._metrics.passthrough_count / total, 2) if total > 0 else 0
                ),
                "llm_compression_count": self._metrics.llm_compression_count,
                "llm_compression_ratio": (
                    round(self._metrics.llm_compression_count / total, 2) if total > 0 else 0
                ),
                "smart_truncate_count": self._metrics.smart_truncate_count,
                "smart_truncate_ratio": (
                    round(self._metrics.smart_truncate_count / total, 2) if total > 0 else 0
                ),
                "llm_timeout_count": self._metrics.llm_timeout_count,
                "llm_fallback_count": self._metrics.llm_fallback_count,
                "avg_processing_time_ms": self._metrics.avg_processing_time_ms,
                "total_processing_time_ms": round(self._metrics.total_processing_time_ms, 2),
            }

    def reset_metrics(self) -> None:
        """Reset performance metrics"""
        with self._metrics_lock:
            self._metrics = PerformanceMetrics()

    # -------------------------------------------------------------------------
    # Configuration interface
    # -------------------------------------------------------------------------

    def set_llm_provider(self, provider: Callable[[str], str] | None) -> None:
        """Set/update LLM provider"""
        self.llm_provider = provider

    def update_thresholds(
        self,
        token_threshold: int | None = None,
        truncate_threshold: int | None = None,
        max_output_tokens: int | None = None,
        llm_timeout: float | None = None,
    ) -> None:
        """Update threshold configuration"""
        if token_threshold is not None:
            self.token_threshold = token_threshold
        if truncate_threshold is not None:
            self.truncate_threshold = truncate_threshold
        if max_output_tokens is not None:
            self.max_output_tokens = max_output_tokens
        if llm_timeout is not None:
            self.llm_timeout = llm_timeout


def get_output_reshaper(
    llm_provider: Callable[[str], str] | None = None,
    **kwargs,
) -> OutputReshaper:
    """
    Get OutputReshaper instance

    Args:
        llm_provider: Optional LLM provider
        **kwargs: Other arguments passed to OutputReshaper

    Returns:
        OutputReshaper instance
    """
    return OutputReshaper(llm_provider=llm_provider, **kwargs)
