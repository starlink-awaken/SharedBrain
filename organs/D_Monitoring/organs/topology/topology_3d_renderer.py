from __future__ import annotations

"""
---
Type: Organ
Status: Active
Layer: D-Monitoring
Owner: '@Prime'
Constraint: '[!!] 3D_VISUALIZATION'
Summary: Topology3DRenderer — 3D实时拓扑可视化，沉浸式系统监控
Tags:
- 3d
- topology
- visualization
- real-time
- webgl
Authority: docs/improvement_plan_unified.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Topology 3d Renderer ≡ Module
# 内涵 ≝ {Topology, 3d, Renderer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Topology3dRenderer)}
# 功能 ⊢ {Topology_3d, 3d_Renderer, Renderer_Init}
# =============================================================================



import logging
import time
from dataclasses import dataclass, field

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path


_log = logging.getLogger(__name__)


@dataclass
class Node3D:
    """3D节点"""

    id: str
    domain: str
    x: float
    y: float
    z: float
    size: float
    color: str
    status: str
    metrics: dict = field(default_factory=dict)


@dataclass
class Edge3D:
    """3D边"""

    source: str
    target: str
    traffic: float
    latency: float
    color: str
    animated: bool = False


class Topology3DRenderer(BaseMembrane):
    """3D拓扑渲染器

    核心能力:
    - 3D空间布局 (域分层)
    - 实时流量动画
    - 故障传播可视化
    - 视角自动跟踪
    - VR/AR支持准备
    """

    # 域的3D层级
    DOMAIN_LAYERS = {
        "Z-Spore": 0,
        "Z-Core": 1,
        "Z-Microkernel": 2,
        "D-Governance": 3,
        "D-Execution": 4,
        "D-Memory": 4,
        "D-Economy": 4,
        "D-Immunity": 4,
        "D-Monitoring": 5,
        "D-Gateway": 5,
        "D-Genesis": 5,
        "D-Harvest": 5,
        "D-KnowledgeIntegration": 5,
        "D-Logos": 5,
        "D-Excretion": 6,
    }

    # 状态颜色
    STATUS_COLORS = {
        "healthy": "#00ff00",
        "degraded": "#ffff00",
        "critical": "#ff0000",
        "unknown": "#808080",
    }

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Monitoring/organs/topology_3d_renderer.py")

        self._nodes: dict[str, Node3D] = {}
        self._edges: list[Edge3D] = []
        self._traffic_history: dict[str, list[float]] = {}

        # 动画状态
        self._animation_frame = 0
        self._last_update = 0.0

    def register_node(
        self, node_id: str, domain: str, status: str = "healthy", metrics: dict | None = None
    ) -> None:
        """注册节点"""
        layer = self.DOMAIN_LAYERS.get(domain, 4)

        # 计算3D位置 (螺旋布局)
        angle = hash(node_id) % 360
        radius = 50 + (layer * 30)
        x = radius * __import__("math").cos(__import__("math").radians(angle))
        y = layer * 40  # 垂直分层
        z = radius * __import__("math").sin(__import__("math").radians(angle))

        node = Node3D(
            id=node_id,
            domain=domain,
            x=x,
            y=y,
            z=z,
            size=10 + (metrics.get("load", 50) / 10) if metrics else 10,
            color=self.STATUS_COLORS.get(status, "#808080"),
            status=status,
            metrics=metrics or {},
        )

        self._nodes[node_id] = node

    def register_edge(
        self, source: str, target: str, traffic: float = 0.0, latency: float = 0.0
    ) -> None:
        """注册边"""
        edge = Edge3D(
            source=source,
            target=target,
            traffic=traffic,
            latency=latency,
            color=self._traffic_color(traffic),
            animated=traffic > 50,
        )
        self._edges.append(edge)

        # 记录流量历史
        key = f"{source}->{target}"
        if key not in self._traffic_history:
            self._traffic_history[key] = []
        self._traffic_history[key].append(traffic)
        if len(self._traffic_history[key]) > 100:
            self._traffic_history[key].pop(0)

    def _traffic_color(self, traffic: float) -> str:
        """根据流量返回颜色"""
        if traffic > 80:
            return "#ff0000"  # 红色 - 高流量
        elif traffic > 50:
            return "#ffff00"  # 黄色 - 中流量
        else:
            return "#00ff00"  # 绿色 - 低流量

    def update_node_status(self, node_id: str, status: str, metrics: dict | None = None) -> None:
        """更新节点状态"""
        if node_id in self._nodes:
            self._nodes[node_id].status = status
            self._nodes[node_id].color = self.STATUS_COLORS.get(status, "#808080")
            if metrics:
                self._nodes[node_id].metrics.update(metrics)
                self._nodes[node_id].size = 10 + (metrics.get("load", 50) / 10)

    def get_scene_data(self) -> dict:
        """获取场景数据 (用于前端渲染)"""
        return {
            "nodes": [
                {
                    "id": n.id,
                    "domain": n.domain,
                    "x": n.x,
                    "y": n.y,
                    "z": n.z,
                    "size": n.size,
                    "color": n.color,
                    "status": n.status,
                    "metrics": n.metrics,
                }
                for n in self._nodes.values()
            ],
            "edges": [
                {
                    "source": e.source,
                    "target": e.target,
                    "traffic": e.traffic,
                    "latency": e.latency,
                    "color": e.color,
                    "animated": e.animated,
                }
                for e in self._edges
            ],
            "timestamp": time.time(),
            "frame": self._animation_frame,
        }

    def animate_traffic(self) -> None:
        """动画帧更新"""
        self._animation_frame += 1
        self._last_update = time.time()

        # 更新边动画状态
        for edge in self._edges:
            if edge.animated:
                # 脉冲效果
                pulse = (self._animation_frame % 30) / 30
                edge.color = f"#{int(255 * pulse):02x}{int(255 * (1 - pulse)):02x}00"

    def detect_anomalies_in_topology(self) -> list[dict]:
        """在拓扑中检测异常"""
        anomalies = []

        # 检测高延迟边
        for edge in self._edges:
            if edge.latency > 100:  # 100ms阈值
                anomalies.append(
                    {
                        "type": "high_latency",
                        "edge": f"{edge.source}->{edge.target}",
                        "latency": edge.latency,
                        "severity": "warning" if edge.latency < 500 else "critical",
                    }
                )

        # 检测离线节点
        for node in self._nodes.values():
            if node.status == "critical":
                anomalies.append(
                    {
                        "type": "node_offline",
                        "node": node.id,
                        "domain": node.domain,
                        "severity": "critical",
                    }
                )

        return anomalies

    def get_view_recommendation(self) -> dict:
        """获取视角推荐"""
        # 如果有异常，推荐视角聚焦异常区域
        anomalies = self.detect_anomalies_in_topology()

        if anomalies:
            # 聚焦第一个异常
            anomaly = anomalies[0]
            if "node" in anomaly:
                node = self._nodes.get(anomaly["node"])
                if node:
                    return {
                        "type": "focus",
                        "target": {"x": node.x, "y": node.y, "z": node.z},
                        "distance": 100,
                        "reason": f"Focus on critical node: {node.id}",
                    }

        # 默认全局视角
        return {
            "type": "overview",
            "target": {"x": 0, "y": 150, "z": 0},
            "distance": 500,
            "reason": "Overview of entire system",
        }

    def get_renderer_stats(self) -> dict:
        """获取渲染器统计"""
        return {
            "nodes_count": len(self._nodes),
            "edges_count": len(self._edges),
            "domains_covered": len({n.domain for n in self._nodes.values()}),
            "animation_frame": self._animation_frame,
            "active_traffic_edges": sum(1 for e in self._edges if e.animated),
        }
