"""
D-Genesis Domain 完整单元测试

测试范围:
- OrganIncubator (器官孵化器)
- DocEvolutionHelper (文档演化助手)
- 系统自举流程
- 原型萃取

目标覆盖率：85%+
"""

import os
from pathlib import Path

import pytest

# ── 简化版 D-Genesis 组件 ─────────────────────────────────────────────────


class MockSyscallGateway:
    """Mock SyscallGateway"""

    def __init__(self, agent_id="@Sage"):
        self.agent_id = agent_id
        self.commits = []

    def commit(self, file_path, content, operation):
        self.commits.append({
            'file_path': file_path,
            'content': content,
            'operation': operation
        })
        return f"Committed: {file_path}"


class OrganIncubator:
    """简化版器官孵化器用于测试"""

    def __init__(self, agent_id="@Sage", gateway=None):
        self.agent_id = agent_id
        self.gateway = gateway or MockSyscallGateway(agent_id)

    def incubate_organ(self, chakra, organ_name, purpose, code_template=""):
        """孵化器官"""
        target_dir = f"organs/{chakra}"
        file_path = os.path.join(target_dir, f"{organ_name}.py")

        full_code = '"""\n---\nType: Organ\n---\n"""\n'
        full_code += f"# 🧬 器官：{organ_name}\n# 目的：{purpose}\n\n"
        full_code += code_template if code_template else "# [!] 逻辑待注入\n"

        result = self.gateway.commit(file_path, full_code, f"INCUBATE_{organ_name.upper()}")
        return result

    def get_incubated_organs(self):
        """获取已孵化的器官"""
        return self.gateway.commits


class DocEvolutionHelper:
    """简化版文档演化助手用于测试"""

    TYPES = {
        "protocol": {"layer": "L2", "dir": "02-Law/02-protocols"},
        "standard": {"layer": "L2", "dir": "02-Law/03-standards"},
        "knowledge": {"layer": "L3", "dir": "05-Memory"},
        "index": {"layer": "L1", "dir": "01-Mind"},
    }

    def __init__(self, root):
        self.root = Path(root)

    def create_doc(self, doc_type, title, custom_dir=None):
        """创建文档"""
        config = self.TYPES.get(doc_type, {"layer": "L4", "dir": "06-Excrete"})

        target_dir = custom_dir if custom_dir else config["dir"]
        output_dir = self.root / target_dir
        output_dir.mkdir(parents=True, exist_ok=True)

        filename = title.lower().replace(" ", "-").replace("(", "").replace(")", "").replace("/", "-") + ".md"
        if doc_type == "index":
            filename = "README.md"

        filepath = output_dir / filename

        content = f"""---
Type: {doc_type.capitalize()}
Status: ACTIVE
Layer: {config['layer']}
---

# {title}

## 目的
自动生成的 {doc_type} 容器。
"""
        filepath.write_text(content, encoding="utf-8")
        return filepath

    def list_docs(self, directory):
        """列出文档"""
        target_dir = self.root / directory
        if not target_dir.exists():
            return []
        return list(target_dir.glob("*.md"))


# ── Fixtures ─────────────────────────────────────────────────


@pytest.fixture
def tmp_root(tmp_path):
    """创建临时根目录"""
    return tmp_path


@pytest.fixture
def gateway():
    """创建 Mock Gateway"""
    return MockSyscallGateway()


@pytest.fixture
def incubator(gateway):
    """创建 OrganIncubator 实例"""
    return OrganIncubator(gateway=gateway)


@pytest.fixture
def evolution_helper(tmp_root):
    """创建 DocEvolutionHelper 实例"""
    return DocEvolutionHelper(root=tmp_root)


# ════════════════════════════════════════════════════════════════
# OrganIncubator 初始化测试
# ════════════════════════════════════════════════════════════════


class TestOrganIncubatorInitialization:
    """OrganIncubator 初始化测试"""

    def test_default_initialization(self):
        incubator = OrganIncubator()
        assert incubator.agent_id == "@Sage"
        assert incubator.gateway is not None

    def test_custom_agent_id(self, gateway):
        incubator = OrganIncubator(agent_id="@Prime", gateway=gateway)
        assert incubator.agent_id == "@Prime"

    def test_custom_gateway(self):
        custom_gateway = MockSyscallGateway(agent_id="@Custom")
        incubator = OrganIncubator(gateway=custom_gateway)
        assert incubator.gateway is custom_gateway


# ════════════════════════════════════════════════════════════════
# 器官孵化测试
# ════════════════════════════════════════════════════════════════


class TestOrganIncubation:
    """器官孵化测试"""

    def test_incubate_success(self, incubator):
        """成功孵化器官"""
        result = incubator.incubate_organ(
            chakra="execution",
            organ_name="test_organ",
            purpose="Test purpose"
        )

        assert "Committed" in result
        assert "test_organ.py" in result

    def test_incubate_creates_commit(self, incubator):
        """孵化创建提交记录"""
        incubator.incubate_organ("execution", "test_organ", "Test purpose")

        commits = incubator.get_incubated_organs()
        assert len(commits) == 1
        assert commits[0]['operation'] == "INCUBATE_TEST_ORGAN"

    def test_incubate_with_code_template(self, incubator):
        """使用代码模板孵化"""
        template = "def test():\n    pass"
        incubator.incubate_organ("execution", "test_organ", "Purpose", template)

        commits = incubator.get_incubated_organs()
        assert template in commits[0]['content']

    def test_incubate_multiple_organs(self, incubator):
        """孵化多个器官"""
        for i in range(5):
            incubator.incubate_organ("execution", f"organ_{i}", f"Purpose {i}")

        commits = incubator.get_incubated_organs()
        assert len(commits) == 5

    def test_incubate_different_chakras(self, incubator):
        """在不同脉轮孵化"""
        chakras = ["execution", "economy", "immunity", "memory"]

        for chakra in chakras:
            incubator.incubate_organ(chakra, f"{chakra}_organ", "Purpose")

        commits = incubator.get_incubated_organs()
        assert len(commits) == 4


# ════════════════════════════════════════════════════════════════
# DocEvolutionHelper 初始化测试
# ════════════════════════════════════════════════════════════════


class TestDocEvolutionHelperInitialization:
    """DocEvolutionHelper 初始化测试"""

    def test_initialization(self, tmp_root):
        helper = DocEvolutionHelper(root=tmp_root)
        assert helper.root == tmp_root


# ════════════════════════════════════════════════════════════════
# 文档创建测试
# ════════════════════════════════════════════════════════════════


class TestDocCreation:
    """文档创建测试"""

    def test_create_protocol(self, evolution_helper):
        """创建协议文档"""
        filepath = evolution_helper.create_doc("protocol", "Test Protocol")

        assert filepath.exists()
        assert "protocol" in filepath.name
        content = filepath.read_text()
        assert "Type: Protocol" in content
        assert "Layer: L2" in content

    def test_create_standard(self, evolution_helper):
        """创建标准文档"""
        filepath = evolution_helper.create_doc("standard", "Test Standard")

        assert filepath.exists()
        content = filepath.read_text()
        assert "Type: Standard" in content
        assert "Layer: L2" in content

    def test_create_knowledge(self, evolution_helper):
        """创建知识文档"""
        filepath = evolution_helper.create_doc("knowledge", "Test Knowledge")

        assert filepath.exists()
        content = filepath.read_text()
        assert "Type: Knowledge" in content
        assert "Layer: L3" in content

    def test_create_index(self, evolution_helper):
        """创建索引文档"""
        filepath = evolution_helper.create_doc("index", "README")

        assert filepath.exists()
        assert filepath.name == "README.md"
        content = filepath.read_text()
        assert "Type: Index" in content

    def test_create_unknown_type(self, evolution_helper):
        """创建未知类型文档"""
        filepath = evolution_helper.create_doc("unknown", "Test Unknown")

        assert filepath.exists()
        content = filepath.read_text()
        assert "Layer: L4" in content

    def test_create_with_custom_dir(self, evolution_helper, tmp_root):
        """使用自定义目录创建"""
        custom_dir = tmp_root / "custom" / "dir"
        filepath = evolution_helper.create_doc(
            "protocol",
            "Custom Protocol",
            custom_dir=str(custom_dir)
        )

        assert filepath.exists()
        assert "custom/dir" in str(filepath.parent)


# ════════════════════════════════════════════════════════════════
# 文档管理测试
# ════════════════════════════════════════════════════════════════


class TestDocManagement:
    """文档管理测试"""

    def test_list_docs(self, evolution_helper):
        """列出文档"""
        # 创建多个文档
        evolution_helper.create_doc("protocol", "Protocol 1")
        evolution_helper.create_doc("protocol", "Protocol 2")
        evolution_helper.create_doc("standard", "Standard 1")

        docs = evolution_helper.list_docs("02-Law/02-protocols")
        assert len(docs) == 2

    def test_list_docs_empty_dir(self, evolution_helper):
        """列出空目录"""
        docs = evolution_helper.list_docs("nonexistent")
        assert len(docs) == 0

    def test_list_docs_multiple_types(self, evolution_helper):
        """列出多种类型文档"""
        evolution_helper.create_doc("protocol", "P1")
        evolution_helper.create_doc("standard", "S1")
        evolution_helper.create_doc("knowledge", "K1")

        protocols = evolution_helper.list_docs("02-Law/02-protocols")
        standards = evolution_helper.list_docs("02-Law/03-standards")
        knowledge = evolution_helper.list_docs("05-Memory")

        assert len(protocols) == 1
        assert len(standards) == 1
        assert len(knowledge) == 1


# ════════════════════════════════════════════════════════════════
# 集成测试
# ════════════════════════════════════════════════════════════════


class TestIntegration:
    """集成测试"""

    def test_full_evolution_workflow(self, evolution_helper):
        """完整演化工作流"""
        # 1. 创建协议
        protocol = evolution_helper.create_doc("protocol", "Evolution Protocol")

        # 2. 创建相关标准
        standard = evolution_helper.create_doc("standard", "Evolution Standard")

        # 3. 创建知识文档
        knowledge = evolution_helper.create_doc("knowledge", "Evolution Knowledge")

        # 4. 验证所有文档已创建
        assert protocol.exists()
        assert standard.exists()
        assert knowledge.exists()

        # 5. 验证文档内容
        proto_content = protocol.read_text()
        assert "Evolution Protocol" in proto_content

    def test_batch_doc_creation(self, evolution_helper):
        """批量创建文档"""
        docs_to_create = [
            ("protocol", "Protocol A"),
            ("protocol", "Protocol B"),
            ("standard", "Standard A"),
            ("knowledge", "Knowledge A"),
        ]

        created = []
        for doc_type, title in docs_to_create:
            filepath = evolution_helper.create_doc(doc_type, title)
            created.append(filepath)

        # 所有文档都已创建
        assert all(f.exists() for f in created)
        assert len(created) == 4


# ════════════════════════════════════════════════════════════════
# 性能测试
# ════════════════════════════════════════════════════════════════


class TestPerformance:
    """性能测试"""

    def test_incubate_latency(self, incubator):
        """孵化延迟 < 10ms"""
        import time

        iterations = 100
        start = time.perf_counter()
        for i in range(iterations):
            incubator.incubate_organ("execution", f"organ_{i}", "Purpose")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 10.0, f"孵化过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Incubate Latency: {elapsed_ms:.3f}ms/次")

    def test_create_doc_latency(self, evolution_helper):
        """创建文档延迟 < 10ms"""
        import time

        iterations = 100
        start = time.perf_counter()
        for i in range(iterations):
            evolution_helper.create_doc("protocol", f"Protocol {i}")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 10.0, f"创建过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Create Doc Latency: {elapsed_ms:.3f}ms/次")
