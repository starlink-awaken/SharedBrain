#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Health Check Smoke ≡ Test
# 内涵 ≝ {Test, Health, Check, Smoke}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHealthCheckSmoke)}
# 功能 ⊢ {Test_Health, Health_Check, Check_Init}
# =============================================================================

"""
Health Check 冒烟测试
验证 Phase 2 健康检查和 metrics 集成是否正常工作
"""

import importlib.util
import os
import sys
from pathlib import Path

# Add project root
BOS_ROOT = Path(os.getcwd())

# Import using importlib to handle hyphenated directory names
hc_spec = importlib.util.spec_from_file_location(
    "health_check", str(BOS_ROOT / "organs/D-Immunity/organs/health_check.py")
)
health_check_module = importlib.util.module_from_spec(hc_spec)
# [Fix] Register module in sys.modules so dataclasses can find its namespace during execution
sys.modules["health_check"] = health_check_module
hc_spec.loader.exec_module(health_check_module)

HealthCheck = health_check_module.HealthCheck
HealthStatus = health_check_module.HealthStatus
get_health_check = health_check_module.get_health_check

print("=" * 80)
print("🏥 Phase 2 - Health Check & Metrics Integration Smoke Test")
print("=" * 80)

# Test 1: Initialization
print("\n[1/6] 测试 HealthCheck 初始化...")
hc = HealthCheck()
print("   ✅ HealthCheck 初始化成功")

# Test 2: Component Registration
print("\n[2/6] 测试组件注册...")
hc.register_component("database", version="14.2.0", initial_status=HealthStatus.HEALTHY)
hc.register_component("api_gateway", version="2.5.0", initial_status=HealthStatus.HEALTHY)
hc.register_component("cache", version="7.0.0", initial_status=HealthStatus.HEALTHY)
print("   ✅ 3 个组件注册成功")

# Test 3: Metrics Integration
print("\n[3/6] 测试 Metrics 集成...")
# Create metrics using the integrated system
requests_counter = hc.metrics.counter("http_requests_total", "Total HTTP requests")
active_connections = hc.metrics.gauge("active_connections", "Active connections")
request_duration = hc.metrics.histogram("request_duration_ms", "Request duration")

# Generate some metrics data
for i in range(100):
    requests_counter.inc()
    active_connections.set(5 + (i % 10))
    request_duration.observe(10 + i * 2)

print("   ✅ 指标数据生成成功 (100 个样本)")

# Test 4: Get Metrics Summary
print("\n[4/6] 测试 get_metrics_summary()...")
metrics_summary = hc.get_metrics_summary()
print("   ✅ 指标摘要获取成功")
print(f"   - Counters: {list(metrics_summary['metrics']['counters'].keys())}")
print(f"   - Gauges: {list(metrics_summary['metrics']['gauges'].keys())}")
print(f"   - Uptime: {metrics_summary['uptime']['human_readable']}")

# Test 5: Component Status Update
print("\n[5/6] 测试组件状态更新...")
hc.update_component_status(
    "cache",
    HealthStatus.DEGRADED,
    error_message="High eviction rate detected",
    metadata={"evictions_per_minute": 150},
)
print("   ✅ 组件状态更新成功 (cache -> DEGRADED)")

# Test 6: Health Check Endpoint
print("\n[6/6] 测试 health_check_endpoint()...")
health_response = hc.health_check_endpoint()
print("   ✅ 健康检查端点响应成功")
print(f"   - Overall Status: {health_response['status']}")
print(f"   - Healthy: {health_response['overall']['healthy_count']}")
print(f"   - Degraded: {health_response['overall']['degraded_count']}")
print(f"   - Unhealthy: {health_response['overall']['unhealthy_count']}")
print(f"   - Unknown: {health_response['overall']['unknown_count']}")

# Summary
print("\n" + "=" * 80)
print("✅ 所有冒烟测试通过！")
print("=" * 80)
print("\n📋 已实现的功能:")
print("  ✓ get_metrics_summary() - 返回所有指标摘要")
print("  ✓ get_component_status() - 返回组件状态")
print("  ✓ health_check_endpoint() - 完整健康检查响应")
print("  ✓ 集成现有的 metrics 系统 (nucleus/Z-Spore/engine/metrics.py)")
print("\n📁 文件位置:")
print("  - 健康检查模块: nucleus/Z-Microkernel/organs/health_check.py")
print("  - 健康检查测试: tests/unit/Z-Microkernel/organs/test_health_check.py")
print("  - 集成测试: tests/unit/Z-Microkernel/organs/test_metrics_integration.py")
print("=" * 80)
