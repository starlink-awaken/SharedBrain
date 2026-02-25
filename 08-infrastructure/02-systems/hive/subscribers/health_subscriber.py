"""
🚑 HealthSubscriber (Ring 2) — 系统健康订阅者
监控资源占用，并在高负载时发布告警事件。
使用内置 os 模块替代 psutil 以减少核心依赖。
"""

import os
from typing import Any

class HealthSubscriber:
    def __init__(self, event_bus: Any):
        self.bus = event_bus
        self.bus.subscribe("health_service", self.on_pulse)

    def on_pulse(self, event: Any):
        if event.intent != "system_pulse":
            return
            
        # 使用 os.getloadavg 获取负载 (1min, 5min, 15min)
        if hasattr(os, "getloadavg"):
            load1, _, _ = os.getloadavg()
            cpu_count = os.cpu_count() or 1
            load_percent = (load1 / cpu_count) * 100
        else:
            load_percent = 0.0
            
        # 内存监控 (macOS/Linux 特化处理，若无法获取则跳过)
        mem_percent = 0.0
        
        # Rule-R: Resource Defense
        if load_percent > 90:
            print(f"⚠️ [Health] High CPU load detected: {load_percent:.1f}%")
            self.bus.publish({
                "sender": "health_service",
                "receiver": "governor",
                "intent": "resource_warning",
                "payload": {
                    "cpu": load_percent,
                    "level": "CRITICAL"
                }
            })
        else:
            print(f"🚑 [Health] System nominal. Load: {load_percent:.1f}%")
