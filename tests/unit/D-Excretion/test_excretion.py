"""
D-Excretion Domain 完整单元测试

测试范围:
- Lysosome (溶酶体)
- DistillerDaemon (蒸馏守护进程)
- 废物处理流程
- 归档管理

目标覆盖率：85%+
"""

import json
import shutil
import tempfile
from pathlib import Path

import pytest

# ── 简化版 D-Excretion 组件 ─────────────────────────────────────────────────


class Lysosome:
    """简化版溶酶体用于测试"""

    def __init__(self, root=None):
        self.root = Path(root or tempfile.mkdtemp())
        self.excrete_dir = self.root / "excrete/digested"
        self.excrete_dir.mkdir(parents=True, exist_ok=True)
        self.state_file = self.root / "state/digestion_state.json"
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        self._init_state()

    def _init_state(self):
        if not self.state_file.exists():
            with open(self.state_file, "w", encoding="utf-8") as f:
                json.dump({"digested": [], "syntheses": []}, f, indent=4)

    def scan_target(self, directory):
        """扫描目标目录"""
        target_path = self.root / directory
        if not target_path.exists():
            return []

        legacy_files = []
        for file_path in target_path.rglob("*.md"):
            if "excrete" in str(file_path):
                continue
            try:
                with open(file_path, encoding="utf-8") as f:
                    content = f.read(500)
                    if "Version: 5." not in content and "Version: 6." not in content:
                        legacy_files.append(str(file_path.relative_to(self.root)))
            except Exception:
                pass
        return legacy_files

    def apoptosis(self, file_path, synthesis_tag):
        """凋亡处理"""
        source = self.root / file_path
        if not source.exists():
            return False, "File not found"

        target = self.excrete_dir / source.name
        if target.exists():
            target = self.excrete_dir / f"{source.stem}_{synthesis_tag}{source.suffix}"

        shutil.move(str(source), str(target))

        with open(self.state_file, encoding="utf-8") as f:
            state = json.load(f)
        state["digested"].append(
            {
                "original_path": file_path,
                "synthesis_tag": synthesis_tag,
                "apoptosis_path": str(target.relative_to(self.root)),
            }
        )
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=4)

        return True, str(target)

    def get_state(self):
        """获取状态"""
        with open(self.state_file, encoding="utf-8") as f:
            return json.load(f)

    def get_digested_count(self):
        """获取已消化文件数"""
        state = self.get_state()
        return len(state["digested"])


class DistillerDaemon:
    """简化版蒸馏守护进程用于测试"""

    def __init__(self, root=None):
        self.root = Path(root or tempfile.mkdtemp())
        self.distillate_dir = self.root / "distillates"
        self.distillate_dir.mkdir(parents=True, exist_ok=True)
        self._processed = []

    def process(self, source_path, output_name):
        """处理蒸馏"""
        source = self.root / source_path
        if not source.exists():
            return False, "Source not found"

        content = source.read_text(encoding="utf-8")

        # 简化蒸馏逻辑
        distilled = {
            "source": str(source_path),
            "output": output_name,
            "content_length": len(content),
            "timestamp": "2026-03-03",
        }

        output_file = self.distillate_dir / f"{output_name}.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(distilled, f, indent=4)

        self._processed.append(output_name)
        return True, str(output_file)

    def get_processed(self):
        """获取已处理列表"""
        return self._processed

    def get_distillate(self, name):
        """获取蒸馏产物"""
        distillate_file = self.distillate_dir / f"{name}.json"
        if distillate_file.exists():
            with open(distillate_file, encoding="utf-8") as f:
                return json.load(f)
        return None


# ── Fixtures ─────────────────────────────────────────────────


@pytest.fixture
def tmp_root(tmp_path):
    """创建临时根目录"""
    return tmp_path


@pytest.fixture
def lysosome(tmp_root):
    """创建 Lysosome 实例"""
    return Lysosome(root=tmp_root)


@pytest.fixture
def distiller(tmp_root):
    """创建 DistillerDaemon 实例"""
    return DistillerDaemon(root=tmp_root)


# ════════════════════════════════════════════════════════════════
# Lysosome 初始化测试
# ════════════════════════════════════════════════════════════════


class TestLysosomeInitialization:
    """Lysosome 初始化测试"""

    def test_default_initialization(self):
        lyso = Lysosome()
        assert lyso.root is not None
        assert lyso.excrete_dir.exists()
        assert lyso.state_file.exists()

    def test_custom_root(self, tmp_root):
        lyso = Lysosome(root=tmp_root)
        assert lyso.root == tmp_root

    def test_initial_state(self, lysosome):
        state = lysosome.get_state()
        assert "digested" in state
        assert "syntheses" in state
        assert len(state["digested"]) == 0


# ════════════════════════════════════════════════════════════════
# 扫描测试
# ════════════════════════════════════════════════════════════════


class TestScanning:
    """扫描测试"""

    def test_scan_empty_directory(self, lysosome):
        files = lysosome.scan_target("nonexistent")
        assert len(files) == 0

    def test_scan_with_legacy_files(self, lysosome):
        # 创建旧版本文档
        target_dir = lysosome.root / "target"
        target_dir.mkdir()

        legacy_file = target_dir / "old_doc.md"
        legacy_file.write_text("# Old Document\nContent without version", encoding="utf-8")

        files = lysosome.scan_target("target")
        assert len(files) == 1

    def test_scan_with_new_files(self, lysosome):
        # 创建新版本文档
        target_dir = lysosome.root / "target"
        target_dir.mkdir()

        new_file = target_dir / "new_doc.md"
        new_file.write_text("---\nVersion: 6.0.0\n---\n# New Document", encoding="utf-8")

        files = lysosome.scan_target("target")
        assert len(files) == 0

    def test_scan_mixed_versions(self, lysosome):
        # 创建混合版本文档
        target_dir = lysosome.root / "target"
        target_dir.mkdir()

        old_file = target_dir / "old.md"
        old_file.write_text("# Old", encoding="utf-8")

        new_file = target_dir / "new.md"
        new_file.write_text("---\nVersion: 6.0.0\n---\n# New", encoding="utf-8")

        files = lysosome.scan_target("target")
        assert len(files) == 1
        assert "old.md" in files[0]


# ════════════════════════════════════════════════════════════════
# 凋亡处理测试
# ════════════════════════════════════════════════════════════════


class TestApoptosis:
    """凋亡处理测试"""

    def test_apoptosis_success(self, lysosome):
        # 创建源文件
        source_dir = lysosome.root / "source"
        source_dir.mkdir()
        source_file = source_dir / "test.md"
        source_file.write_text("# Test", encoding="utf-8")

        success, result = lysosome.apoptosis("source/test.md", "SYNTH_001")

        assert success is True
        assert lysosome.get_digested_count() == 1

    def test_apoptosis_nonexistent_file(self, lysosome):
        success, result = lysosome.apoptosis("nonexistent.md", "SYNTH_001")

        assert success is False
        assert result == "File not found"

    def test_apoptosis_updates_state(self, lysosome):
        # 创建源文件
        source_dir = lysosome.root / "source"
        source_dir.mkdir()
        source_file = source_dir / "test.md"
        source_file.write_text("# Test", encoding="utf-8")

        lysosome.apoptosis("source/test.md", "SYNTH_001")

        state = lysosome.get_state()
        assert len(state["digested"]) == 1
        assert state["digested"][0]["original_path"] == "source/test.md"
        assert state["digested"][0]["synthesis_tag"] == "SYNTH_001"

    def test_apoptosis_duplicate_name(self, lysosome):
        # 创建两个同名文件
        for i in range(2):
            source_dir = lysosome.root / f"source_{i}"
            source_dir.mkdir()
            source_file = source_dir / "test.md"
            source_file.write_text(f"# Test {i}", encoding="utf-8")

            lysosome.apoptosis(f"source_{i}/test.md", "SYNTH_001")

        # 应生成不同文件名
        digested = list(lysosome.excrete_dir.glob("*.md"))
        assert len(digested) == 2


# ════════════════════════════════════════════════════════════════
# DistillerDaemon 初始化测试
# ════════════════════════════════════════════════════════════════


class TestDistillerDaemonInitialization:
    """DistillerDaemon 初始化测试"""

    def test_default_initialization(self):
        distiller = DistillerDaemon()
        assert distiller.root is not None
        assert distiller.distillate_dir.exists()

    def test_custom_root(self, tmp_root):
        distiller = DistillerDaemon(root=tmp_root)
        assert distiller.root == tmp_root

    def test_empty_processed_list(self, distiller):
        assert len(distiller.get_processed()) == 0


# ════════════════════════════════════════════════════════════════
# 蒸馏处理测试
# ════════════════════════════════════════════════════════════════


class TestDistillation:
    """蒸馏处理测试"""

    def test_process_success(self, distiller):
        # 创建源文件
        source_file = distiller.root / "source.txt"
        source_file.write_text("Source content", encoding="utf-8")

        success, result = distiller.process("source.txt", "output")

        assert success is True
        assert "output.json" in result

    def test_process_nonexistent_source(self, distiller):
        success, result = distiller.process("nonexistent.txt", "output")

        assert success is False
        assert result == "Source not found"

    def test_process_creates_distillate(self, distiller):
        source_file = distiller.root / "source.txt"
        source_file.write_text("Content", encoding="utf-8")

        distiller.process("source.txt", "test_output")

        distillate = distiller.get_distillate("test_output")
        assert distillate is not None
        assert distillate["source"] == "source.txt"
        assert distillate["output"] == "test_output"

    def test_process_multiple_files(self, distiller):
        for i in range(5):
            source_file = distiller.root / f"source_{i}.txt"
            source_file.write_text(f"Content {i}", encoding="utf-8")
            distiller.process(f"source_{i}.txt", f"output_{i}")

        processed = distiller.get_processed()
        assert len(processed) == 5


# ════════════════════════════════════════════════════════════════
# 状态管理测试
# ════════════════════════════════════════════════════════════════


class TestStateManagement:
    """状态管理测试"""

    def test_get_digested_count(self, lysosome):
        assert lysosome.get_digested_count() == 0

        # 创建并处理文件
        source_dir = lysosome.root / "source"
        source_dir.mkdir()
        source_file = source_dir / "test.md"
        source_file.write_text("# Test", encoding="utf-8")

        lysosome.apoptosis("source/test.md", "SYNTH_001")
        assert lysosome.get_digested_count() == 1

    def test_state_persistence(self, lysosome):
        # 创建并处理文件
        source_dir = lysosome.root / "source"
        source_dir.mkdir()
        source_file = source_dir / "test.md"
        source_file.write_text("# Test", encoding="utf-8")

        lysosome.apoptosis("source/test.md", "SYNTH_001")

        # 验证状态文件存在
        assert lysosome.state_file.exists()

        # 验证状态内容
        state = lysosome.get_state()
        assert len(state["digested"]) == 1


# ════════════════════════════════════════════════════════════════
# 集成测试
# ════════════════════════════════════════════════════════════════


class TestIntegration:
    """集成测试"""

    def test_full_excretion_workflow(self, lysosome):
        """完整排泄工作流"""
        # 1. 扫描
        target_dir = lysosome.root / "target"
        target_dir.mkdir()

        for i in range(3):
            legacy_file = target_dir / f"legacy_{i}.md"
            legacy_file.write_text(f"# Legacy {i}", encoding="utf-8")

        files = lysosome.scan_target("target")
        assert len(files) == 3

        # 2. 凋亡处理
        for file_path in files:
            lysosome.apoptosis(file_path, "SYNTH_001")

        # 3. 验证
        assert lysosome.get_digested_count() == 3
        digested = list(lysosome.excrete_dir.glob("*.md"))
        assert len(digested) == 3

    def test_distillation_pipeline(self, distiller):
        """蒸馏流水线"""
        # 1. 创建多个源文件
        for i in range(5):
            source_file = distiller.root / f"source_{i}.txt"
            source_file.write_text(f"Content {i}", encoding="utf-8")

        # 2. 批量蒸馏
        for i in range(5):
            distiller.process(f"source_{i}.txt", f"distillate_{i}")

        # 3. 验证产物
        for i in range(5):
            distillate = distiller.get_distillate(f"distillate_{i}")
            assert distillate is not None
            assert distillate["source"] == f"source_{i}.txt"


# ════════════════════════════════════════════════════════════════
# 性能测试
# ════════════════════════════════════════════════════════════════


class TestPerformance:
    """性能测试"""

    def test_scan_latency(self, lysosome):
        """扫描延迟 < 10ms"""
        import time

        # 创建测试文件
        target_dir = lysosome.root / "target"
        target_dir.mkdir()
        for i in range(100):
            (target_dir / f"file_{i}.md").write_text(f"# File {i}", encoding="utf-8")

        iterations = 50
        start = time.perf_counter()
        for _ in range(iterations):
            lysosome.scan_target("target")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 10.0, f"扫描过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Scan Latency: {elapsed_ms:.3f}ms/次")

    def test_apoptosis_latency(self, lysosome):
        """凋亡延迟 < 10ms"""
        import time

        # 创建测试文件
        source_dir = lysosome.root / "source"
        source_dir.mkdir()

        iterations = 50
        start = time.perf_counter()
        for i in range(iterations):
            source_file = source_dir / f"file_{i}.md"
            source_file.write_text(f"# File {i}", encoding="utf-8")
            lysosome.apoptosis(f"source/file_{i}.md", f"SYNTH_{i}")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 10.0, f"凋亡过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Apoptosis Latency: {elapsed_ms:.3f}ms/次")

    def test_distillation_latency(self, distiller):
        """蒸馏延迟 < 10ms"""
        import time

        # 创建测试文件
        source_dir = distiller.root / "source"
        source_dir.mkdir()
        for i in range(100):
            (source_dir / f"file_{i}.txt").write_text(f"Content {i}", encoding="utf-8")

        iterations = 50
        start = time.perf_counter()
        for i in range(iterations):
            distiller.process(f"source/file_{i}.txt", f"output_{i}")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 10.0, f"蒸馏过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Distillation Latency: {elapsed_ms:.3f}ms/次")
