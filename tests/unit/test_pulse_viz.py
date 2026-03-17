import pytest
from rich.panel import Panel
from bin.bos_cli.pulse import get_topology_panel, make_layout

def test_topology_panel_rendering():
    """验证拓扑看板的渲染逻辑。"""
    panel = get_topology_panel()
    assert isinstance(panel, Panel)
    assert "Topology" in panel.title
    # 验证是否包含核心节点描述
    content = str(panel.renderable)
    assert "Nucleus" in content or "D-" in content

def test_layout_includes_topology():
    """验证布局是否包含 topology 区域。"""
    layout = make_layout()
    # 检查是否存在 topology 命名区域
    assert "topology" in str(layout.tree) or "topology" in [l.name for l in layout.children]
