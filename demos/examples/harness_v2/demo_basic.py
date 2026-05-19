from __future__ import annotations
#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Demo Basic ≡ Module
# 内涵 ≝ {Demo, Basic}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, DemoBasic)}
# 功能 ⊢ {Demo_Basic, Init_Demo, Validate_Basic}
# =============================================================================

"""
---
Type: Example
Status: ACTIVE
Version: 2.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L4-Operations
Summary: Harness V2 基础使用示例
Tags:
  - example
  - harness
  - demo
---

Harness V2 基础功能演示

使用方法:
    python3 docs/archive/legacy_20260428/demos/examples/harness_v2/demo_basic.py

依赖:
    - Python 3.10+
    - pyyaml
    - psutil
"""

import importlib.util
from pathlib import Path

bootstrap_path = Path(__file__).with_name("bootstrap.py")
spec = importlib.util.spec_from_file_location("demos_bootstrap", bootstrap_path)
if spec is None or spec.loader is None:
    raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
bootstrap_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap_module)
ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path

ROOT = ensure_project_root_on_sys_path()

# 导入组件
from nucleus.Z_Microkernel.infrastructure.config.harness_config import HarnessConfig
from nucleus.Z_Microkernel.utilities.output_reshaper import OutputReshaper


def demo_config():
    """演示配置加载"""
    print("=" * 60)
    print("演示1: 配置加载")
    print("=" * 60)

    # 尝试加载配置文件
    config_path = ROOT / "configs" / "harness" / "default.yaml"

    if config_path.exists():
        config = HarnessConfig.load(str(config_path))
        print("✅ 配置文件加载成功")
        print(f"   版本: {config.get('harness', {}).get('version', 'unknown')}")
        print(f"   Ollama地址: {config.get('ollama_base_url', 'not set')}")
    else:
        print(f"⚠️ 配置文件不存在: {config_path}")
        print("   使用默认配置")

    print()


def demo_reshaper():
    """演示输出整形"""
    print("=" * 60)
    print("演示2: OutputReshaper")
    print("=" * 60)

    # 创建reshaper实例
    reshaper = OutputReshaper(token_threshold=2000, truncate_threshold=5000, llm_timeout=0.5)

    # 测试1: 短文本 - 直接透传
    short_text = "这是一个简短的错误信息。"
    result = reshaper.reshape(short_text)
    print(f"测试1 - 短文本({len(short_text)}字符):")
    print(f"   策略: {result.strategy_used.value}")
    print(f"   原始token: {result.original_tokens}")
    print()

    # 测试2: 中等长度 - 智能截断
    medium_text = "\n".join(
        [f"Error line {i}: Something went wrong at step {i}" for i in range(100)]
    )
    result = reshaper.reshape(medium_text)
    print(f"测试2 - 中等文本({len(medium_text)}字符, {len(medium_text.splitlines())}行):")
    print(f"   策略: {result.strategy_used.value}")
    print(f"   压缩后行数: {result.compressed_output.count(chr(10)) + 1}")
    print(
        f"   压缩比: {result.original_tokens}/{result.compressed_tokens if result.compressed_tokens else 'N/A'}"
    )
    print()

    # 测试3: 长文本 - 智能截断
    long_text = "\n".join([f"Log entry {i}: {'A' * 50}" for i in range(200)])
    long_text += "\n\nError: Critical failure at line 150\n"
    long_text += "Exception: Database connection timeout\n"
    result = reshaper.reshape(long_text)
    print(f"测试3 - 长文本({len(long_text)}字符, {len(long_text.splitlines())}行):")
    print(f"   策略: {result.strategy_used.value}")
    print("   输出预览:")
    print(f"   {result.compressed_output[:200]}...")
    print()


def demo_metrics():
    """演示指标收集"""
    print("=" * 60)
    print("演示3: 指标收集")
    print("=" * 60)

    try:
        from prometheus_client import CollectorRegistry, Counter, Histogram

        registry = CollectorRegistry()
        counter = Counter("demo_requests", "Demo requests", registry=registry)
        histogram = Histogram("demo_latency", "Demo latency", registry=registry)

        # 模拟请求
        import time

        counter.inc()
        with histogram.time():
            time.sleep(0.001)  # 1ms

        print("✅ Prometheus指标创建成功")
        print(f"   Counter值: {counter._value.get()}")
        sample_count = sum(1 for _ in histogram.collect()[0].samples if _.name.endswith("_count"))
        print(f"   Histogram样本数: {sample_count}")
    except ImportError:
        print("⚠️ prometheus_client未安装")
        print("   运行: pip install prometheus-client")

    print()


def main():
    """主程序"""
    print("\n" + "=" * 60)
    print("Harness V2 基础功能演示")
    print("=" * 60 + "\n")

    demo_config()
    demo_reshaper()
    demo_metrics()

    print("=" * 60)
    print("演示完成!")
    print("=" * 60)


if __name__ == "__main__":
    main()
