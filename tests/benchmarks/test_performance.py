"""
性能基准测试套件

测试核心组件的性能特征：
- EnvResolver 路径解析性能
- LinkManager 符号链接操作性能
- SandboxManager 沙盒管理性能
"""

import os
import sys
import tempfile
import time
from pathlib import Path

# 添加 engine 到路径
BOS_ROOT = Path(__file__).parent.parent.parent  # tests/benchmarks -> tests -> /
zspore_path = str(BOS_ROOT / "nucleus" / "Z-Spore")
engine_path = str(BOS_ROOT / "nucleus" / "Z-Spore" / "engine")
init_path = str(BOS_ROOT / "nucleus" / "Z-Spore" / "init")
sys.path.insert(0, zspore_path)
sys.path.insert(0, engine_path)
sys.path.insert(0, init_path)

from base_membrane import _SandboxManager
from bootstrap import LinkManager
from env_resolver import EnvResolver
from performance_benchmark import BenchmarkResult, PerformanceBenchmark, benchmark


class BenchmarkEnvResolver:
    """EnvResolver 性能基准测试"""

    def __init__(self):
        # 设置测试环境
        os.environ["BOS_ROOT"] = str(BOS_ROOT)

        # 设置一些测试路径别名
        os.environ["NUCLEUS"] = str(BOS_ROOT / "nucleus")
        os.environ["ZSPORE_ENGINE"] = str(BOS_ROOT / "nucleus" / "Z-Spore" / "engine")
        os.environ["ZMICROKERNEL"] = str(BOS_ROOT / "nucleus" / "Z-Microkernel")
        os.environ["ORGANS"] = str(BOS_ROOT / "organs")
        os.environ["ORGANS_DEXECUTION"] = str(BOS_ROOT / "organs" / "D-Execution")

        # 重置单例
        EnvResolver._instance = None
        self.resolver = EnvResolver()
        self.benchmark = PerformanceBenchmark()

    @benchmark("env_resolver_simple_resolve", 1000)
    def test_simple_resolve(self):
        """测试简单路径解析"""
        self.resolver.resolve("NUCLEUS")

    @benchmark("env_resolver_nested_resolve", 1000)
    def test_nested_resolve(self):
        """测试嵌套路径解析"""
        self.resolver.resolve("ZSPORE_ENGINE")

    @benchmark("env_resolver_cache_hit", 1000)
    def test_cache_hit(self):
        """测试缓存命中"""
        self.resolver.resolve("NUCLEUS")  # 预热
        self.resolver.resolve("NUCLEUS")  # 应该命中缓存

    @benchmark("env_resolver_batch_resolve", 100)
    def test_batch_resolve(self):
        """测试批量路径解析"""
        paths = [
            "NUCLEUS",
            "ZSPORE_ENGINE",
            "ZMICROKERNEL",
            "ORGANS",
            "ORGANS_DEXECUTION",
        ]
        for path in paths:
            self.resolver.resolve(path)

    def run_all(self) -> list[BenchmarkResult]:
        """运行所有基准测试"""
        results = []
        results.append(self.test_simple_resolve())
        results.append(self.test_nested_resolve())
        results.append(self.test_cache_hit())
        results.append(self.test_batch_resolve())
        return results


class BenchmarkLinkManager:
    """LinkManager 性能基准测试"""

    def __init__(self):
        self.benchmark = PerformanceBenchmark()
        self.temp_dir = tempfile.mkdtemp()
        self.link_manager = LinkManager(
            workspace=Path(self.temp_dir) / "target",
            spore_root=Path(self.temp_dir) / "source"
        )

        # 创建测试目录结构
        self.source_dir = Path(self.temp_dir) / "source"
        self.target_dir = Path(self.temp_dir) / "target"
        self.source_dir.mkdir(parents=True)
        self.target_dir.mkdir(parents=True)

        # 创建一些测试文件
        for i in range(10):
            (self.source_dir / f"file{i}.txt").write_text(f"content {i}")

    @benchmark("link_manager_create_symlink", 100)
    def test_create_symlink(self):
        """测试创建符号链接"""
        src = self.source_dir / "file0.txt"
        dst = self.target_dir / f"link_{time.time()}.txt"
        self.link_manager.create_or_update_link(str(src), str(dst))

    @benchmark("link_manager_verify_symlink", 100)
    def test_verify_symlink(self):
        """测试验证符号链接"""
        src = self.source_dir / "file1.txt"
        dst = self.target_dir / f"verify_link_{time.time()}.txt"
        self.link_manager.create_or_update_link(str(src), str(dst))
        self.link_manager.verify_symlink(dst, src)

    @benchmark("link_manager_update_symlink", 100)
    def test_update_symlink(self):
        """测试更新符号链接"""
        src1 = self.source_dir / "file2.txt"
        src2 = self.source_dir / "file3.txt"
        dst = self.target_dir / f"update_link_{time.time()}.txt"
        self.link_manager.create_or_update_link(str(src1), str(dst))
        self.link_manager.create_or_update_link(str(src2), str(dst))

    @benchmark("link_manager_batch_create", 20)
    def test_batch_create(self):
        """测试批量创建符号链接"""
        links = []
        for i in range(5):
            src = self.source_dir / f"file{i % 10}.txt"
            dst = self.target_dir / f"batch_link_{time.time()}_{i}.txt"
            links.append((str(src), str(dst)))

        self.link_manager.batch_create_or_update_links(links)

    def run_all(self) -> list[BenchmarkResult]:
        """运行所有基准测试"""
        results = []
        results.append(self.test_create_symlink())
        results.append(self.test_verify_symlink())
        results.append(self.test_update_symlink())
        results.append(self.test_batch_create())
        return results

    def cleanup(self):
        """清理测试环境"""
        import shutil
        shutil.rmtree(self.temp_dir)


class BenchmarkSandboxManager:
    """SandboxManager 性能基准测试"""

    def __init__(self):
        self.benchmark = PerformanceBenchmark()

    @benchmark("sandbox_manager_activate", 1000)
    def test_activate(self):
        """测试激活沙盒"""
        # 重置状态
        _SandboxManager._active = False
        _SandboxManager._ref_count = 0
        _SandboxManager.activate()

    @benchmark("sandbox_manager_deactivate", 1000)
    def test_deactivate(self):
        """测试停用沙盒"""
        # 激活沙盒
        _SandboxManager._active = True
        _SandboxManager._ref_count = 1
        _SandboxManager.deactivate()

    @benchmark("sandbox_manager_activate_deactivate", 1000)
    def test_activate_deactivate(self):
        """测试激活和停用沙盒"""
        _SandboxManager._active = False
        _SandboxManager._ref_count = 0
        _SandboxManager.activate()
        _SandboxManager.deactivate()

    @benchmark("sandbox_manager_get_stats", 1000)
    def test_get_stats(self):
        """测试获取统计信息"""
        _SandboxManager.get_stats()

    def run_all(self) -> list[BenchmarkResult]:
        """运行所有基准测试"""
        results = []
        results.append(self.test_activate())
        results.append(self.test_deactivate())
        results.append(self.test_activate_deactivate())
        results.append(self.test_get_stats())
        return results


def run_comprehensive_benchmark():
    """运行完整的基准测试套件"""
    print("=" * 80)
    print("B-OS 性能基准测试套件")
    print("=" * 80)
    print()

    # EnvResolver 基准测试
    print("1. EnvResolver 路径解析性能")
    print("-" * 80)
    env_bench = BenchmarkEnvResolver()
    env_results = env_bench.run_all()
    for result in env_results:
        result.print()

    # LinkManager 基准测试
    print()
    print("2. LinkManager 符号链接操作性能")
    print("-" * 80)
    link_bench = BenchmarkLinkManager()
    link_results = link_bench.run_all()
    for result in link_results:
        result.print()
    link_bench.cleanup()

    # SandboxManager 基准测试
    print()
    print("3. SandboxManager 沙盒管理性能")
    print("-" * 80)
    sandbox_bench = BenchmarkSandboxManager()
    sandbox_results = sandbox_bench.run_all()
    for result in sandbox_results:
        result.print()

    # 总结
    print()
    print("=" * 80)
    print("基准测试总结")
    print("=" * 80)
    print(f"EnvResolver 测试: {len(env_results)} 个")
    print(f"LinkManager 测试: {len(link_results)} 个")
    print(f"SandboxManager 测试: {len(sandbox_results)} 个")
    print(f"总计: {len(env_results) + len(link_results) + len(sandbox_results)} 个测试")


if __name__ == "__main__":
    run_comprehensive_benchmark()
