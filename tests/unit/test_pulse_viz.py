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
# Test Pulse Viz ≡ Test
# 内涵 ≝ {Test, Pulse, Viz}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPulseViz)}
# 功能 ⊢ {Test_Pulse, Pulse_Viz, Viz_Init}
# =============================================================================

from collections import Counter

from rich.panel import Panel

from bin.bos_cli.pulse import get_topology_panel, make_layout


def test_topology_panel_rendering():
    """验证拓扑看板的渲染逻辑。"""
    node_counter = Counter({"memory": 3, "execution": 5, "gateway": 1})
    panel = get_topology_panel(node_counter)
    assert isinstance(panel, Panel)
    assert "Topology" in panel.title or "Neuro" in panel.title
    content = str(panel.renderable)
    assert "MEMORY" in content or "Nucleus" in content


def test_layout_includes_topology():
    """验证布局是否包含 topology 区域。"""
    layout = make_layout()

    # 深度检查子布局
    def has_layout(node, name):
        if node.name == name:
            return True
        for child in node.children:
            if has_layout(child, name):
                return True
        return False

    assert has_layout(layout, "topology")
