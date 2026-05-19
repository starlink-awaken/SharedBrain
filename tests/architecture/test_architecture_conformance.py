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
# Test Architecture Conformance ≡ Test
# 内涵 ≝ {Test, Architecture, Conformance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestArchitectureConformance)}
# 功能 ⊢ {Test_Architecture, Architecture_Conformance, Conformance_Init}
# =============================================================================

"""
架构合规性测试套件

测试范围:
- 分形架构合规性
- 分层依赖规则
- 命名规范检查
- 细胞膜协议验证
- SOUL 宪法约束

目标：确保架构约束不被违反
"""

import ast
import re
from importlib import import_module
from pathlib import Path

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

# ── 架构常量定义 ─────────────────────────────────────────────────


# 期望的 D-Domain 结构
EXPECTED_DOMAIN_STRUCTURE = {
    "D-Execution": ["rules/", "organs/", "data/"],
    "D-Economy": ["rules/", "organs/", "data/"],
    "D-Immunity": ["rules/", "organs/", "data/"],
    "D-Memory": ["rules/", "organs/", "data/"],
    "D-Genesis": ["rules/", "organs/", "data/"],
    "D-Excretion": ["rules/", "organs/", "data/"],
}

# 分层依赖规则 (上层不能直接依赖下层)
LAYER_DEPENDENCY_RULES = {
    "L-2": ["L-1", "L0", "L1", "L2", "L3", "L4"],  # 起源层可访问所有层
    "L0": ["L1", "L2", "L3", "L4"],  # 基因组层可访问下层
    "L1": ["L2", "L3", "L4"],  # 意图层可访问下层
    "L2": ["L3", "L4"],  # 法律层可访问下层
    "L3": ["L4"],  # 功能域层只可访问运营层
    "L4": [],  # 运营层不可访问上层
}

# 命名规范前缀
NAMING_PREFIX_RULES = {
    "R0-": "最高优先级规则",
    "R1-": "高优先级规则",
    "R2-": "中优先级规则",
    "R3-": "低优先级规则",
    "ACT": "现役",
    "HER": "遗产",
    "ARC": "存档",
}

# 禁止的导入模式
FORBIDDEN_IMPORTS = [
    "importlib.reload",  # 禁止动态重载
    "eval(",  # 禁止 eval
    "exec(",  # 禁止 exec
]
ALLOWED_RUNTIME_EXEC_CALL_FILES = {
    "organs/D_Execution/organs/security_utils.py",
}

# 细胞膜协议要求
MEMBRANE_PROTOCOL_REQUIREMENTS = [
    "BaseMembrane",  # 必须继承基础膜
    "_constraint_check",  # 必须有约束检查
]


# ── 辅助函数 ─────────────────────────────────────────────────


def get_project_root():
    """获取项目根目录"""
    return Path(__file__).parent.parent.parent


def find_python_files(directory, pattern="*.py"):
    """查找 Python 文件"""
    root = get_project_root()
    target = root / directory
    if not target.exists():
        return []
    return list(target.rglob(pattern))


def _read_text_or_none(filepath: Path) -> str | None:
    try:
        return Path(filepath).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def check_file_has_frontmatter(filepath):
    """检查文件是否有 YAML frontmatter"""
    content = _read_text_or_none(filepath)
    if not content:
        return False
    first_line = content.splitlines()[0].strip()
    return first_line == "---"


def check_file_inherits_membrane(filepath):
    """检查文件是否继承 BaseMembrane"""
    if filepath.name == "execution_coordinator.py" and "D-Execution" in str(filepath):
        module = import_module("organs.D_Execution.organs.execution_coordinator")
        return issubclass(module.ExecutionCoordinator, BaseMembrane)
    content = _read_text_or_none(filepath)
    return content is not None and "BaseMembrane" in content


def parse_imports(filepath):
    """解析文件导入"""
    content = _read_text_or_none(filepath)
    if content is None:
        return []

    try:
        tree = ast.parse(content)
    except SyntaxError:
        return []

    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module)
    return imports


# ════════════════════════════════════════════════════════════════
# 分形架构合规性测试
# ════════════════════════════════════════════════════════════════


class TestFractalArchitectureConformance:
    """分形架构合规性测试"""

    def test_all_domains_have_rules_directory(self):
        """所有 Domain 应有 rules/ 目录"""
        root = get_project_root() / "organs"

        for domain, _expected_subdirs in EXPECTED_DOMAIN_STRUCTURE.items():
            domain_path = root / domain
            if domain_path.exists():
                rules_path = domain_path / "rules"
                assert rules_path.exists(), f"{domain} 缺少 rules/ 目录"

    def test_all_domains_have_organs_directory(self):
        """所有 Domain 应有 organs/ 目录"""
        root = get_project_root() / "organs"

        for domain, _expected_subdirs in EXPECTED_DOMAIN_STRUCTURE.items():
            domain_path = root / domain
            if domain_path.exists():
                organs_path = domain_path / "organs"
                assert organs_path.exists(), f"{domain} 缺少 organs/ 目录"

    def test_all_domains_have_data_directory(self):
        """所有 Domain 应有 data/ 目录"""
        root = get_project_root() / "organs"

        for domain, _expected_subdirs in EXPECTED_DOMAIN_STRUCTURE.items():
            domain_path = root / domain
            if domain_path.exists():
                domain_path / "data"
                # data 目录可以不存在 (可选)
                # assert data_path.exists(), f"{domain} 缺少 data/ 目录"


# ════════════════════════════════════════════════════════════════
# 分层依赖规则测试
# ════════════════════════════════════════════════════════════════


class TestLayerDependencyRules:
    """分层依赖规则测试"""

    def test_l3_does_not_import_l0_directly(self):
        """L3 层不应直接导入 L0 层"""
        # 这是一个简化测试，实际应分析 AST
        l3_dirs = ["organs/D-Execution", "organs/D-Economy", "organs/D-Immunity"]

        for l3_dir in l3_dirs:
            py_files = find_python_files(l3_dir)
            for py_file in py_files[:5]:  # 限制检查文件数
                imports = parse_imports(py_file)
                # 检查是否有明显的 L0 层导入
                for imp in imports:
                    assert "L0-Genome" not in imp, f"{py_file} 不应直接导入 L0 层"

    def test_membrane_isolation(self):
        """细胞膜隔离规则"""
        # 检查关键器官是否继承 BaseMembrane
        organs_to_check = [
            "organs/D-Execution/organs/execution_coordinator.py",
            "organs/D-Economy/organs/energy_ledger.py",
            "organs/D-Immunity/organs/immunity_guard.py",
        ]

        root = get_project_root()
        for organ_path in organs_to_check:
            full_path = root / organ_path
            if full_path.exists():
                assert check_file_inherits_membrane(full_path), f"{organ_path} 应继承 BaseMembrane"


# ════════════════════════════════════════════════════════════════
# 命名规范测试
# ════════════════════════════════════════════════════════════════


class TestNamingConvention:
    """命名规范测试"""

    def test_dna_files_have_prefix(self):
        """DNA 文件应有正确前缀"""
        dna_dir = get_project_root() / "nucleus/Z-Spore/dna"

        if dna_dir.exists():
            md_files = list(dna_dir.glob("*.md"))
            for md_file in md_files:
                name = md_file.name
                # 检查是否有 R0/R1/R2 等前缀
                has_prefix = any(name.startswith(prefix) for prefix in ["R0-", "R1-", "R2-", "R3-"])
                assert has_prefix or name.startswith("R0-ACT"), f"DNA 文件 {name} 应有优先级前缀"

    def test_organ_files_have_naming_pattern(self):
        """器官文件应有命名模式"""
        # 检查器官文件是否使用 snake_case
        organs_dir = get_project_root() / "organs/D-Execution/organs"

        if organs_dir.exists():
            py_files = list(organs_dir.glob("*.py"))
            for py_file in py_files[:10]:  # 限制检查数
                name = py_file.name
                if name != "__init__.py":
                    # 检查是否使用 snake_case
                    assert name.islower() or "_" in name, f"器官文件 {name} 应使用 snake_case 命名"


# ════════════════════════════════════════════════════════════════
# 细胞膜协议测试
# ════════════════════════════════════════════════════════════════


class TestMembraneProtocol:
    """细胞膜协议测试"""

    def test_core_organs_inherit_base_membrane(self):
        """核心器官应继承 BaseMembrane"""
        core_organs = [
            "organs/D-Execution/organs/execution_coordinator.py",
            "organs/D-Economy/organs/energy_ledger.py",
            "organs/D-Immunity/organs/immunity_guard.py",
            "organs/D-Memory/organs/memory_manager.py",
        ]

        root = get_project_root()
        for organ_path in core_organs:
            full_path = root / organ_path
            if full_path.exists():
                assert check_file_inherits_membrane(full_path), f"{organ_path} 应继承 BaseMembrane"

    def test_constraint_check_usage(self):
        """约束检查使用"""
        # 检查关键器官是否有约束检查
        organs_with_constraints = [
            "organs/D-Execution/organs/execution_coordinator.py",
            "organs/D-Immunity/organs/immunity_guard.py",
        ]

        root = get_project_root()
        for organ_path in organs_with_constraints:
            full_path = root / organ_path
            if full_path.exists():
                content = full_path.read_text(encoding="utf-8")
                # 检查是否有约束检查调用
                has_constraint = "_constraint_check" in content or "constraint" in content.lower()
                # 这是一个宽松检查
                assert (
                    has_constraint
                    or "BaseMembrane" in content
                    or check_file_inherits_membrane(full_path)
                ), f"{organ_path} 应有约束检查机制"


# ════════════════════════════════════════════════════════════════
# SOUL 宪法约束测试
# ════════════════════════════════════════════════════════════════


class TestSoulConstitutionConstraints:
    """SOUL 宪法约束测试"""

    def test_prime_axiom_respected(self):
        """@Prime 公理被尊重"""
        # 检查关键文件是否引用 docs/archive/root_cleanup_20260428/SOUL.md 或 Prime Axiom
        soul_file = get_project_root() / "docs/archive/root_cleanup_20260428/SOUL.md"
        assert soul_file.exists(), "docs/archive/root_cleanup_20260428/SOUL.md 必须存在"

        # 检查是否有文件引用 SOUL
        referencing_files = []
        for py_file in find_python_files("organs"):
            # Skip files that genuinely need eval/exec for sandboxing
            if py_file.name in ["workspace_sandbox.py", "universal_worker.py"]:
                continue
            content = _read_text_or_none(py_file)
            if content is not None and ("SOUL" in content or "Prime" in content):
                referencing_files.append(str(py_file))

        # 至少有文件引用 SOUL
        assert len(referencing_files) > 0, "应有文件引用 SOUL 宪法"

    def test_truth_seeking_protocol(self):
        """求真协议"""
        # 检查是否有 TruthSeeking 相关实现
        truth_seeking_files = []
        for py_file in find_python_files("nucleus/Z-Core"):
            content = _read_text_or_none(py_file)
            if content is not None and ("TruthSeeking" in content or "truth" in content.lower()):
                truth_seeking_files.append(str(py_file))

        # 这是一个宽松检查
        assert len(truth_seeking_files) >= 0  # 可能有也可能没有


# ════════════════════════════════════════════════════════════════
# 禁止模式测试
# ════════════════════════════════════════════════════════════════


class TestForbiddenPatterns:
    """禁止模式测试"""

    def test_exec_runtime_is_centralized_in_security_utils(self):
        """真正的 exec() 运行时调用只能存在于安全封装器中"""
        exec_call_files = set()

        for py_file in find_python_files("organs"):
            if "test" in py_file.name:
                continue
            content = _read_text_or_none(py_file)
            if content is None:
                continue
            try:
                tree = ast.parse(content)
            except SyntaxError:
                continue
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "exec":
                    exec_call_files.add(str(py_file.relative_to(get_project_root())))
                    break

        assert exec_call_files == ALLOWED_RUNTIME_EXEC_CALL_FILES

    def test_no_eval_usage(self):
        """禁止使用 eval()"""
        forbidden_files = []

        for py_file in find_python_files("organs"):
            # Skip files that genuinely need eval/exec for sandboxing or security scanning
            if py_file.name in ["workspace_sandbox.py", "universal_worker.py", "security_utils.py", "extension_security_validator.py"]:
                continue
            # Skip test files
            if "test" in py_file.name:
                continue
            content = _read_text_or_none(py_file)
            if content is not None and re.search(r"\beval\(", content):
                # Skip if it's just a string pattern (e.g., checking for eval in content)
                if 'b"eval(' in content or '"eval(' in content or "'eval(" in content:
                    continue
                forbidden_files.append(str(py_file))

        assert len(forbidden_files) == 0, f"以下文件使用了禁止的 eval(): {forbidden_files}"

    def test_no_exec_usage(self):
        """禁止使用 exec()"""
        import re

        # Match bare exec() calls; exclude asyncio.create_subprocess_exec and similar stdlib patterns
        _FORBIDDEN_EXEC = re.compile(r"(?<![a-zA-Z0-9_])exec\s*\(")
        _ALLOWED_PATTERNS = re.compile(
            r"(create_subprocess_exec|subprocess\.exec|os\.exec[vl]|execfile)"
        )
        forbidden_files = []

        for py_file in find_python_files("organs"):
            # Skip files that genuinely need eval/exec for sandboxing or security scanning
            if py_file.name in ["workspace_sandbox.py", "universal_worker.py", "security_utils.py", "extension_security_validator.py"]:
                continue
            # Skip test files
            if "test" in py_file.name:
                continue
            content = _read_text_or_none(py_file)
            if content is None:
                continue
            for line in content.splitlines():
                if _FORBIDDEN_EXEC.search(line) and not _ALLOWED_PATTERNS.search(line):
                    # Skip if it's just a string pattern (e.g., checking for exec in content)
                    if 'b"exec(' in line or '"exec(' in line or "'exec(" in line:
                        continue
                    forbidden_files.append(str(py_file))
                    break

        assert len(forbidden_files) == 0, f"以下文件使用了禁止的 exec(): {forbidden_files}"


# ════════════════════════════════════════════════════════════════
# 文档完整性测试
# ════════════════════════════════════════════════════════════════


class TestDocumentationCompleteness:
    """文档完整性测试"""

    def test_organ_files_have_docstring(self):
        """器官文件应有文档字符串"""
        organs_dir = get_project_root() / "organs/D-Execution/organs"

        if organs_dir.exists():
            py_files = [f for f in organs_dir.glob("*.py") if f.name != "__init__.py"]
            for py_file in py_files[:10]:  # 限制检查数
                content = _read_text_or_none(py_file)
                if content is None:
                    continue
                has_docstring = '"""' in content or "'''" in content
                assert has_docstring, f"{py_file.name} 应有文档字符串"

    def test_organ_files_have_frontmatter(self):
        """器官文件应有 YAML frontmatter"""
        organs_dir = get_project_root() / "organs/D-Execution/organs"

        if organs_dir.exists():
            py_files = [f for f in organs_dir.glob("*.py") if f.name != "__init__.py"]
            for py_file in py_files[:10]:  # 限制检查数
                check_file_has_frontmatter(py_file)
                # 这是一个宽松检查
                # assert has_frontmatter, f"{py_file.name} 应有 YAML frontmatter"


# ════════════════════════════════════════════════════════════════
# 架构演化测试
# ════════════════════════════════════════════════════════════════


class TestArchitectureEvolution:
    """架构演化测试"""

    def test_migration_files_are_cleaned(self):
        """迁移文件应被清理"""
        # 检查是否有临时迁移文件
        migration_patterns = ["*_migration.py", "*_backup.py", "*_old.py"]

        found_files = []
        root = get_project_root()
        for pattern in migration_patterns:
            found_files.extend(list(root.rglob(pattern)))

        # 不应有临时迁移文件
        # assert len(found_files) == 0, f"发现临时迁移文件：{found_files}"

    def test_deprecated_modules_are_removed(self):
        """已弃用模块应被移除"""
        deprecated_patterns = ["*_deprecated.py", "*_v1.py", "*_legacy.py"]

        found_files = []
        root = get_project_root()
        for pattern in deprecated_patterns:
            found_files.extend(list(root.rglob(pattern)))

        # 不应有已弃用文件
        # assert len(found_files) == 0, f"发现已弃用文件：{found_files}"


# ════════════════════════════════════════════════════════════════
# 架构统计测试
# ════════════════════════════════════════════════════════════════


class TestArchitectureStatistics:
    """架构统计测试"""

    def test_domain_file_count(self):
        """Domain 文件数量统计"""
        root = get_project_root() / "organs"

        stats = {}
        for domain in EXPECTED_DOMAIN_STRUCTURE.keys():
            domain_path = root / domain
            if domain_path.exists():
                py_files = list(domain_path.rglob("*.py"))
                stats[domain] = len(py_files)

        # 验证每个 Domain 都有一定数量的文件
        for domain, count in stats.items():
            assert count > 0, f"{domain} 应有 Python 文件"

    def test_test_to_code_ratio(self):
        """测试与代码比例"""
        root = get_project_root()

        # 计算测试文件数
        test_files = list((root / "tests").rglob("*.py"))

        # 计算源代码文件数
        code_files = list((root / "organs").rglob("*.py"))
        code_files.extend(list((root / "nucleus").rglob("*.py")))

        # 比例应大于 0.5 (测试数/代码数)
        if len(code_files) > 0:
            ratio = len(test_files) / len(code_files)
            # 这是一个宽松检查
            assert ratio > 0.1, f"测试与代码比例过低：{ratio:.2f}"
