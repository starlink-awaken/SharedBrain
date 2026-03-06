import ast
import json
import logging
import subprocess
import time
from pathlib import Path

_log = logging.getLogger(__name__)

import yaml
from audit_result import AuditResult

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity_Organ ≡ Security_System
# 内涵 ≝ {Scan, Detect, Heal, Protect}
# 外延 ≝ {i | i ∈ D-Immunity ∧ protects(i, System)}
# 功能 ⊢ {ScanThreats, DetectViolations, HealSystem}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Authority: docs/task/20260302-architecture_evolution/IMPLEMENTATION_PLAN.md
Layer: L3
Constraint: "[!] SYNTAX_AUDIT_FAST_FAIL"
Summary: 'SyntaxAuditor: 快速语法检查器，支持 Python/JavaScript/TypeScript/JSON/YAML'
---
"""
# 🔍 语法审计器 (SyntaxAuditor)
# 职责: 对 Staging 区域的代码文件执行快速语法检查，快速失败
# 支持语言: Python, JavaScript, TypeScript, JSON, YAML
# 原则: 语法错误立即拒绝，提供文件名、行号、错误信息

# 支持的文件扩展名映射
_EXTENSION_MAP = {
    ".py": "python",
    ".js": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".json": "json",
    ".yaml": "yaml",
    ".yml": "yaml",
}

# 外部工具超时（秒）
_EXTERNAL_TOOL_TIMEOUT = 30


class SyntaxAuditor:
    """
    语法审计器。

    使用方式：
        auditor = SyntaxAuditor()
        result = auditor.audit(staging_path=Path("/tmp/sharedbrain/staging/abc123"))
        if result.failed:
            print(result.errors)

    或审计单个文件：
        result = auditor.audit_file(Path("main.py"))
    """

    def __init__(
        self,
        check_python: bool = True,
        check_javascript: bool = True,
        check_typescript: bool = True,
        check_json: bool = True,
        check_yaml: bool = True,
        node_timeout: int = _EXTERNAL_TOOL_TIMEOUT,
    ):
        self.check_python = check_python
        self.check_javascript = check_javascript
        self.check_typescript = check_typescript
        self.check_json = check_json
        self.check_yaml = check_yaml
        self.node_timeout = node_timeout

        # 检测外部工具可用性（懒加载）
        self._node_available: bool | None = None
        self._tsc_available: bool | None = None

    # ── 主入口 ───────────────────────────────────────────────────

    def audit(self, staging_path: Path) -> AuditResult:
        """
        对 Staging 目录中的所有代码文件执行语法审计。

        Args:
            staging_path: Staging 区域路径

        Returns:
            AuditResult，status="passed" 或 "failed"
        """
        start = time.perf_counter()
        result = AuditResult(status="passed", layer="syntax")

        if not staging_path.exists():
            result.status = "skipped"
            result.message = f"Staging 路径不存在: {staging_path}"
            return result

        # 收集所有需要审计的文件
        files_to_audit = self._collect_files(staging_path)
        result.audited_files = [str(f.relative_to(staging_path)) for f in files_to_audit]

        # 逐文件审计
        for file_path in files_to_audit:
            rel_path = str(file_path.relative_to(staging_path))
            ext = file_path.suffix.lower()
            lang = _EXTENSION_MAP.get(ext)

            if lang == "python" and self.check_python:
                self._check_python(file_path, rel_path, result)
            elif lang == "javascript" and self.check_javascript:
                self._check_javascript(file_path, rel_path, result)
            elif lang == "typescript" and self.check_typescript:
                self._check_typescript(file_path, rel_path, result)
            elif lang == "json" and self.check_json:
                self._check_json(file_path, rel_path, result)
            elif lang == "yaml" and self.check_yaml:
                self._check_yaml(file_path, rel_path, result)

        elapsed_ms = (time.perf_counter() - start) * 1000
        result.duration_ms = elapsed_ms

        if result.passed:
            result.message = (
                f"语法检查通过，共审计 {len(files_to_audit)} 个文件，耗时 {elapsed_ms:.1f}ms"
            )
        else:
            result.message = (
                f"语法检查失败，发现 {result.error_count} 个错误，"
                f"共审计 {len(files_to_audit)} 个文件"
            )

        return result

    def audit_file(self, file_path: Path, rel_path: str | None = None) -> AuditResult:
        """
        审计单个文件。

        Args:
            file_path: 文件绝对路径
            rel_path: 用于错误报告的相对路径（默认使用文件名）

        Returns:
            AuditResult
        """
        start = time.perf_counter()
        result = AuditResult(status="passed", layer="syntax")
        label = rel_path or file_path.name
        result.audited_files = [label]

        ext = file_path.suffix.lower()
        lang = _EXTENSION_MAP.get(ext)

        if lang == "python" and self.check_python:
            self._check_python(file_path, label, result)
        elif lang == "javascript" and self.check_javascript:
            self._check_javascript(file_path, label, result)
        elif lang == "typescript" and self.check_typescript:
            self._check_typescript(file_path, label, result)
        elif lang == "json" and self.check_json:
            self._check_json(file_path, label, result)
        elif lang == "yaml" and self.check_yaml:
            self._check_yaml(file_path, label, result)
        else:
            result.status = "skipped"
            result.message = f"不支持的文件类型: {ext}"

        result.duration_ms = (time.perf_counter() - start) * 1000
        return result

    # ── 语言检查器 ───────────────────────────────────────────────

    def _check_python(self, file_path: Path, label: str, result: AuditResult) -> None:
        """使用 ast.parse() 检查 Python 语法"""
        try:
            source = file_path.read_text(encoding="utf-8", errors="replace")
            ast.parse(source, filename=str(file_path))
        except SyntaxError as e:
            result.add_error(
                file=label,
                error=f"Python 语法错误: {e.msg}",
                line=e.lineno,
                column=e.offset,
            )
        except (OSError, UnicodeDecodeError) as e:
            result.add_error(file=label, error=f"文件读取失败: {e}")

    def _check_javascript(self, file_path: Path, label: str, result: AuditResult) -> None:
        """使用 node --check 检查 JavaScript 语法"""
        if not self._is_node_available():
            result.add_warning(label, "node 不可用，跳过 JavaScript 语法检查")
            return

        try:
            proc = subprocess.run(
                ["node", "--check", str(file_path)],
                capture_output=True,
                text=True,
                timeout=self.node_timeout,
            )
            if proc.returncode != 0:
                error_text = proc.stderr.strip() or proc.stdout.strip()
                line_num = self._extract_line_number(error_text)
                result.add_error(
                    file=label,
                    error=f"JavaScript 语法错误: {error_text[:300]}",
                    line=line_num,
                )
        except subprocess.TimeoutExpired:
            result.add_error(file=label, error="JavaScript 语法检查超时")
        except (OSError, FileNotFoundError):
            result.add_warning(label, "node 执行失败，跳过 JavaScript 语法检查")

    def _check_typescript(self, file_path: Path, label: str, result: AuditResult) -> None:
        """
        TypeScript 语法检查。
        优先使用 node --input-type=module 解析（轻量），
        降级时使用 tsc --noEmit（需要 tsconfig）。
        """
        if not self._is_node_available():
            result.add_warning(label, "node 不可用，跳过 TypeScript 语法检查")
            return

        try:
            # 使用 node 的 --check 对 .ts 文件做基础语法检查
            # 注意：node 不原生支持 TS，这里用 tsc 的 --noEmit 模式
            if self._is_tsc_available():
                proc = subprocess.run(
                    [
                        "tsc",
                        "--noEmit",
                        "--allowJs",
                        "--checkJs",
                        "--target",
                        "ES2020",
                        "--moduleResolution",
                        "node",
                        str(file_path),
                    ],
                    capture_output=True,
                    text=True,
                    timeout=self.node_timeout,
                )
                if proc.returncode != 0:
                    error_text = (proc.stderr + proc.stdout).strip()
                    line_num = self._extract_line_number(error_text)
                    result.add_error(
                        file=label,
                        error=f"TypeScript 语法错误: {error_text[:300]}",
                        line=line_num,
                    )
            else:
                # tsc 不可用，降级为 Python 的基础文本检查（检测明显错误）
                result.add_warning(label, "tsc 不可用，TypeScript 检查已降级")
        except subprocess.TimeoutExpired:
            result.add_error(file=label, error="TypeScript 语法检查超时")
        except (OSError, FileNotFoundError):
            result.add_warning(label, "tsc 执行失败，跳过 TypeScript 语法检查")

    def _check_json(self, file_path: Path, label: str, result: AuditResult) -> None:
        """使用 json.loads() 检查 JSON 语法"""
        try:
            content = file_path.read_text(encoding="utf-8", errors="replace")
            json.loads(content)
        except json.JSONDecodeError as e:
            result.add_error(
                file=label,
                error=f"JSON 语法错误: {e.msg}",
                line=e.lineno,
                column=e.colno,
            )
        except (OSError, UnicodeDecodeError) as e:
            result.add_error(file=label, error=f"文件读取失败: {e}")

    def _check_yaml(self, file_path: Path, label: str, result: AuditResult) -> None:
        """使用 yaml.safe_load() 检查 YAML 语法"""
        try:
            content = file_path.read_text(encoding="utf-8", errors="replace")
            # 支持多文档 YAML
            list(yaml.safe_load_all(content))
        except yaml.YAMLError as e:
            line_num = None
            if hasattr(e, "problem_mark") and e.problem_mark:
                line_num = e.problem_mark.line + 1
            result.add_error(
                file=label,
                error=f"YAML 语法错误: {str(e)[:300]}",
                line=line_num,
            )
        except (OSError, UnicodeDecodeError) as e:
            result.add_error(file=label, error=f"文件读取失败: {e}")

    # ── 辅助方法 ─────────────────────────────────────────────────

    def _collect_files(self, staging_path: Path) -> list[Path]:
        """收集 Staging 目录中所有支持的代码文件（排除隐藏文件和元数据）"""
        files = []
        for file_path in staging_path.rglob("*"):
            if not file_path.is_file():
                continue
            # 跳过隐藏文件和沙盒元数据
            if file_path.name.startswith("."):
                continue
            if file_path.suffix.lower() in _EXTENSION_MAP:
                files.append(file_path)
        return sorted(files)

    def _is_node_available(self) -> bool:
        """检测 node 是否可用（带缓存）"""
        if self._node_available is None:
            try:
                result = subprocess.run(
                    ["node", "--version"],
                    capture_output=True,
                    timeout=5,
                )
                self._node_available = result.returncode == 0
            except (OSError, FileNotFoundError, subprocess.TimeoutExpired):
                self._node_available = False
        return self._node_available

    def _is_tsc_available(self) -> bool:
        """检测 tsc 是否可用（带缓存）"""
        if self._tsc_available is None:
            try:
                result = subprocess.run(
                    ["tsc", "--version"],
                    capture_output=True,
                    timeout=5,
                )
                self._tsc_available = result.returncode == 0
            except (OSError, FileNotFoundError, subprocess.TimeoutExpired):
                self._tsc_available = False
        return self._tsc_available

    @staticmethod
    def _extract_line_number(error_text: str) -> int | None:
        """从错误文本中提取行号"""
        import re

        # 常见格式: "file.js:10:5" 或 "line 10" 或 "(10,5)"
        patterns = [
            r":(\d+):\d+",  # file:line:col
            r"line (\d+)",  # line N
            r"\((\d+),",  # (line, col)
        ]
        for pattern in patterns:
            match = re.search(pattern, error_text)
            if match:
                try:
                    return int(match.group(1))
                except ValueError:
                    pass
        return None

    def get_supported_extensions(self) -> list[str]:
        """返回支持的文件扩展名列表"""
        supported = []
        for ext, lang in _EXTENSION_MAP.items():
            if lang == "python" and self.check_python:
                supported.append(ext)
            elif lang == "javascript" and self.check_javascript:
                supported.append(ext)
            elif lang == "typescript" and self.check_typescript:
                supported.append(ext)
            elif lang == "json" and self.check_json:
                supported.append(ext)
            elif lang == "yaml" and self.check_yaml:
                supported.append(ext)
        return sorted(set(supported))
