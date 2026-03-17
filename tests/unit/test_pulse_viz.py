import pytest
from unittest.mock import patch
from rich.panel import Panel
from bin.bos_cli.pulse import get_topology_panel, make_layout

def test_topology_panel_rendering():
    """验证拓扑看板的渲染逻辑。"""
    with patch("bin.bos_cli.pulse.bos_call") as mock_call:
        mock_call.return_value = {
            "status": "success",
            "results": [{"sub": "D-Memory", "pred": "depends_on", "obj": "Nucleus"}]
        }
        panel = get_topology_panel()
        assert isinstance(panel, Panel)
        assert "Topology" in panel.title
        # 验证是否包含核心节点描述
        content = str(panel.renderable)
        assert "Nucleus" in content or "D-" in content

def test_layout_includes_topology():
    """验证布局是否包含 topology 区域。"""
    layout = make_layout()
    # 深度检查子布局
    def has_layout(l, name):
        if l.name == name: return True
        for child in l.children:
            if has_layout(child, name): return True
        return False
        
    assert has_layout(layout, "topology")
