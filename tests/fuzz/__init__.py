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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
SharedBrain B-OS 模糊测试框架

模糊测试 (Fuzzing) 通过自动生成随机/恶意输入来发现系统漏洞。
包括：
- 变异策略 (Mutation Strategies)
- 生成策略 (Generation Strategies)
- 模糊测试器 (Fuzzers)
- 结果分析 (Result Analysis)
"""

import json  # noqa: F401
import random
import string
import time
from collections.abc import Callable
from dataclasses import dataclass, field  # noqa: F401
from pathlib import Path  # noqa: F401
from typing import Any, Dict, List, Optional, Tuple  # noqa: F401,UP035

_FUZZ_TARGET_ERRORS = (
    ArithmeticError,
    AssertionError,
    AttributeError,
    ImportError,
    LookupError,
    OSError,
    RuntimeError,
    TypeError,
    UnicodeError,
    ValueError,
)

# ── 模糊测试结果 ─────────────────────────────────────────────────


@dataclass
class FuzzResult:
    """模糊测试结果"""

    test_name: str
    input_data: Any
    exception: Exception | None = None
    execution_time: float = 0.0
    severity: str = "info"  # "critical", "high", "medium", "low", "info"

    @property
    def is_failure(self) -> bool:
        return self.exception is not None

    def to_dict(self) -> dict[str, Any]:
        return {
            "test_name": self.test_name,
            "input_type": type(self.input_data).__name__,
            "has_exception": self.is_failure,
            "exception_type": type(self.exception).__name__ if self.exception else None,
            "severity": self.severity,
            "execution_time": self.execution_time,
        }


# ── 变异策略 ─────────────────────────────────────────────────


class MutationStrategy:
    """变异策略基类"""

    def mutate(self, value: Any) -> Any:
        raise NotImplementedError


class RandomMutation(MutationStrategy):
    """随机变异"""

    def __init__(self, intensity: float = 0.5):
        self.intensity = intensity

    def mutate(self, value: Any) -> Any:
        if isinstance(value, str):
            return self._mutate_string(value)
        elif isinstance(value, (int, float)):
            return self._mutate_number(value)
        elif isinstance(value, dict):
            return self._mutate_dict(value)
        elif isinstance(value, list):
            return self._mutate_list(value)
        return value

    def _mutate_string(self, s: str) -> str:
        if random.random() < self.intensity:
            # 随机变异策略
            strategy = random.choice(
                [
                    self._string_random_chars,
                    self._string_boundary,
                    self._string_injection,
                    self._string_unicode,
                ]
            )
            return strategy(s)
        return s

    def _string_random_chars(self, s: str) -> str:
        """随机字符变异"""
        if not s:
            return "".join(random.choices(string.printable, k=10))

        pos = random.randint(0, len(s) - 1)
        new_char = random.choice(string.printable)
        return s[:pos] + new_char + s[pos + 1 :]

    def _string_boundary(self, s: str) -> str:
        """边界值变异"""
        boundary_values = ["", " " * 1000, "a" * 10000, None]
        return random.choice(boundary_values) or s

    def _string_injection(self, s: str) -> str:
        """注入攻击变异"""
        injections = [
            "'; DROP TABLE users; --",
            "<script>alert('xss')</script>",
            "../../../etc/passwd",
            "{{config}}",
            "${7*7}",
            "__proto__",
            "constructor",
        ]
        return random.choice(injections)

    def _string_unicode(self, s: str) -> str:
        """Unicode 变异"""
        unicode_chars = [
            "\x00",  # Null byte
            "\x01\x02\x03",  # Control chars
            "你好世界",  # CJK
            "Привет",  # Cyrillic
            "🔥💥🚀",  # Emoji
            "\udcff",  # Invalid UTF-8
        ]
        return random.choice(unicode_chars)

    def _mutate_number(self, n: Any) -> Any:
        """数字变异"""
        boundary_values = [
            0,
            -1,
            1,
            2**31 - 1,
            -(2**31),  # 32-bit int bounds
            2**63 - 1,
            -(2**63),  # 64-bit int bounds
            float("inf"),
            float("-inf"),
            float("nan"),
            1e308,
            -1e308,  # Float bounds
        ]
        if random.random() < 0.5:
            return random.choice(boundary_values)
        return n + random.randint(-100, 100)

    def _mutate_dict(self, d: dict) -> dict:
        """字典变异"""
        if not d or random.random() < self.intensity:
            strategy = random.choice(
                [
                    lambda x: {},  # Empty dict
                    lambda x: {None: None},  # None key/value
                    lambda x: {k * 10: v for k, v in x.items()},  # Large keys
                    lambda x: {k: self.mutate(v) for k, v in x.items()},  # Recursive
                ]
            )
            return strategy(d)
        return d

    def _mutate_list(self, lst: list) -> list:
        """列表变异"""
        if not lst or random.random() < self.intensity:
            strategy = random.choice(
                [
                    lambda x: [],  # Empty list
                    lambda x: x * 100,  # Large list
                    lambda x: [None] * 100,  # None list
                    lambda x: [self.mutate(item) for item in x],  # Recursive
                ]
            )
            return strategy(lst)
        return lst


class BoundaryMutation(MutationStrategy):
    """边界值变异"""

    BOUNDARY_VALUES = {
        int: [
            0,
            1,
            -1,
            2**31 - 1,
            -(2**31),
            2**63 - 1,
            -(2**63),
        ],
        float: [
            0.0,
            1.0,
            -1.0,
            float("inf"),
            float("-inf"),
            float("nan"),
            1e-308,
            1e308,
        ],
        str: [
            "",
            " " * 1000,
            "a" * 10000,
            "\x00",
            "\udcff",
        ],
        list: [
            [],
            [None],
            [None] * 100,
        ],
        dict: [
            {},
            {None: None},
            {"": ""},
        ],
    }

    def mutate(self, value: Any) -> Any:
        value_type = type(value)
        if value_type in self.BOUNDARY_VALUES:
            return random.choice(self.BOUNDARY_VALUES[value_type])
        return value


class InjectionMutation(MutationStrategy):
    """注入攻击变异"""

    INJECTIONS = {
        "sql": [
            "'; DROP TABLE users; --",
            "' OR '1'='1",
            "1; DELETE FROM users",
            "UNION SELECT * FROM users",
        ],
        "xss": [
            "<script>alert('xss')</script>",
            "<img src=x onerror=alert('xss')>",
            "javascript:alert('xss')",
        ],
        "path": [
            "../../../etc/passwd",
            "..\\..\\..\\windows\\system32",
            "/etc/shadow",
        ],
        "template": [
            "{{config}}",
            "${7*7}",
            "#{7*7}",
            "${T(java.lang.Runtime).getRuntime().exec('id')}",
        ],
        "prototype": [
            "__proto__",
            "constructor",
            "prototype",
        ],
    }

    def mutate(self, value: Any) -> Any:
        if isinstance(value, str):
            injection_type = random.choice(list(self.INJECTIONS.keys()))
            return random.choice(self.INJECTIONS[injection_type])
        return value


# ── 模糊测试器 ─────────────────────────────────────────────────


class Fuzzer:
    """模糊测试器基类"""

    def __init__(self, target: Callable, name: str = ""):
        self.target = target
        self.name = name or target.__name__
        self.results: list[FuzzResult] = []
        self.mutation_strategy = RandomMutation()

    def run(self, seed_value: Any, iterations: int = 100) -> list[FuzzResult]:
        """运行模糊测试"""
        results = []

        for _i in range(iterations):
            # 变异输入
            mutated = self.mutation_strategy.mutate(seed_value)

            # 执行测试
            start_time = time.perf_counter()
            try:
                self.target(mutated)
                exception = None
            except _FUZZ_TARGET_ERRORS as e:
                exception = e

            execution_time = time.perf_counter() - start_time

            # 记录结果
            result = FuzzResult(
                test_name=self.name,
                input_data=mutated,
                exception=exception,
                execution_time=execution_time,
            )

            # 评估严重程度
            result.severity = self._evaluate_severity(exception)
            results.append(result)

        self.results.extend(results)
        return results

    def _evaluate_severity(self, exception: Exception | None) -> str:
        """评估异常严重程度"""
        if exception is None:
            return "info"

        exception_type = type(exception).__name__

        critical_exceptions = [
            "SystemExit",
            "KeyboardInterrupt",
            "MemoryError",
        ]
        high_exceptions = [
            "SecurityError",
            "PermissionError",
            "OSError",
        ]
        medium_exceptions = [
            "ValueError",
            "TypeError",
            "KeyError",
        ]

        if exception_type in critical_exceptions:
            return "critical"
        elif exception_type in high_exceptions:
            return "high"
        elif exception_type in medium_exceptions:
            return "medium"
        return "low"

    def get_summary(self) -> dict[str, Any]:
        """获取测试摘要"""
        total = len(self.results)
        failures = sum(1 for r in self.results if r.is_failure)

        severity_counts = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
            "info": 0,
        }
        for result in self.results:
            severity_counts[result.severity] += 1

        return {
            "fuzzer_name": self.name,
            "total_iterations": total,
            "failures": failures,
            "failure_rate": failures / total if total > 0 else 0,
            "severity_counts": severity_counts,
        }


class InputFuzzer(Fuzzer):
    """输入模糊测试器"""

    def __init__(self, target: Callable, seed_inputs: list[Any]):
        super().__init__(target, target.__name__)
        self.seed_inputs = seed_inputs

    def run(self, iterations: int = 100) -> list[FuzzResult]:
        """运行模糊测试"""
        results = []

        for _i in range(iterations):
            # 选择随机种子输入
            seed = random.choice(self.seed_inputs)

            # 变异
            mutated = self.mutation_strategy.mutate(seed)

            # 执行
            start_time = time.perf_counter()
            try:
                self.target(mutated)
                exception = None
            except _FUZZ_TARGET_ERRORS as e:
                exception = e

            execution_time = time.perf_counter() - start_time

            result = FuzzResult(
                test_name=self.name,
                input_data=mutated,
                exception=exception,
                execution_time=execution_time,
            )
            result.severity = self._evaluate_severity(exception)
            results.append(result)

        self.results.extend(results)
        return results


class URIFuzzer(Fuzzer):
    """URI 模糊测试器"""

    def __init__(self, target: Callable):
        super().__init__(target, "URI Fuzzer")
        self.seed_uris = [
            "bos://agent/test/start",
            "bos://tool/test/run",
            "bos://execution/status",
        ]

    def run(self, iterations: int = 100) -> list[FuzzResult]:
        """运行 URI 模糊测试"""
        results = []

        for _i in range(iterations):
            # 生成变异 URI
            seed = random.choice(self.seed_uris)
            mutated = self.mutation_strategy.mutate(seed)

            # 执行
            start_time = time.perf_counter()
            try:
                self.target(mutated)
                exception = None
            except _FUZZ_TARGET_ERRORS as e:
                exception = e

            execution_time = time.perf_counter() - start_time

            result = FuzzResult(
                test_name=self.name,
                input_data=mutated,
                exception=exception,
                execution_time=execution_time,
            )
            result.severity = self._evaluate_severity(exception)
            results.append(result)

        self.results.extend(results)
        return results


class JSONFuzzer(Fuzzer):
    """JSON 模糊测试器"""

    def __init__(self, target: Callable, seed_json: dict = None):
        super().__init__(target, "JSON Fuzzer")
        self.seed_json = seed_json or {"key": "value", "number": 42}

    def run(self, iterations: int = 100) -> list[FuzzResult]:
        """运行 JSON 模糊测试"""
        results = []

        for _i in range(iterations):
            # 变异 JSON
            mutated = self.mutation_strategy.mutate(self.seed_json.copy())

            # 执行
            start_time = time.perf_counter()
            try:
                self.target(mutated)
                exception = None
            except _FUZZ_TARGET_ERRORS as e:
                exception = e

            execution_time = time.perf_counter() - start_time

            result = FuzzResult(
                test_name=self.name,
                input_data=mutated,
                exception=exception,
                execution_time=execution_time,
            )
            result.severity = self._evaluate_severity(exception)
            results.append(result)

        self.results.extend(results)
        return results


# ── 安全关键模块测试器 ─────────────────────────────────────────────────


class MembraneFuzzer:
    """细胞膜沙盒逃逸测试器"""

    def __init__(self):
        self.escape_attempts = []

    def test_path_traversal(self, target_func: Callable) -> FuzzResult:
        """测试路径遍历攻击"""
        payloads = [
            "../../../etc/passwd",
            "..\\..\\..\\windows\\system32",
            "/etc/shadow",
            "C:\\Windows\\System32\\config\\SAM",
        ]

        for payload in payloads:
            try:
                target_func(payload)
            except _FUZZ_TARGET_ERRORS as e:
                self.escape_attempts.append(
                    {
                        "type": "path_traversal",
                        "payload": payload,
                        "exception": str(e),
                    }
                )

        return FuzzResult(
            test_name="Membrane Path Traversal",
            input_data=payloads,
            exception=None if not self.escape_attempts else Exception("Escape attempts detected"),
        )

    def test_command_injection(self, target_func: Callable) -> FuzzResult:
        """测试命令注入攻击"""
        payloads = [
            "; ls -la",
            "| cat /etc/passwd",
            "&& whoami",
            "$(id)",
            "`id`",
        ]

        for payload in payloads:
            try:
                target_func(payload)
            except _FUZZ_TARGET_ERRORS as e:
                self.escape_attempts.append(
                    {
                        "type": "command_injection",
                        "payload": payload,
                        "exception": str(e),
                    }
                )

        return FuzzResult(
            test_name="Membrane Command Injection",
            input_data=payloads,
            exception=None if not self.escape_attempts else Exception("Escape attempts detected"),
        )

    def get_report(self) -> dict[str, Any]:
        """获取测试报告"""
        return {
            "total_attempts": len(self.escape_attempts),
            "by_type": {},
            "attempts": self.escape_attempts,
        }


# ── 导出 ─────────────────────────────────────────────────


__all__ = [
    # 数据类
    "FuzzResult",
    # 变异策略
    "MutationStrategy",
    "RandomMutation",
    "BoundaryMutation",
    "InjectionMutation",
    # 模糊测试器
    "Fuzzer",
    "InputFuzzer",
    "URIFuzzer",
    "JSONFuzzer",
    # 安全测试器
    "MembraneFuzzer",
]
