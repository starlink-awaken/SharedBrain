import pytest
import os
import asyncio
from organs.D_Genesis.organs.auto_healer import AutoHealer
from organs.D_Memory.organs.fact_graph import Graph

@pytest.mark.asyncio
async def test_auto_healer_distills_procedural_memory(tmp_path, monkeypatch):
    """验证 AutoHealer 修复成功后是否产生程序性记忆。"""
    # 准备环境
    healer = AutoHealer()
    
    # 模拟沙盒验证始终成功
    def mock_run_sandbox(*args, **kwargs):
        return True, "Mock tests passed"
    monkeypatch.setattr(healer, "_run_sandbox_validation", mock_run_sandbox)
    
    # 模拟广播不报错
    async def mock_broadcast(*args, **kwargs):
        return {"status": "success"}
    monkeypatch.setattr(healer, "_broadcast_healing_fact", mock_broadcast)

    # 准备模拟文件
    target_file = tmp_path / "broken.py"
    target_file.write_text("def x(): pass")
    
    # 执行修复
    await healer.heal(
        failure_pattern="division by zero",
        target_file=str(target_file),
        proposed_code="def x(): return 1/1"
    )
    
    # 验证 FactGraph 是否存入了程序性记忆
    facts = Graph.query(pred="resolved_by")
    assert len(facts) > 0
    
    # 检查元数据
    found = False
    for f in facts:
        import json
        meta = json.loads(f["metadata"])
        if meta.get("type") == "procedural" and "division by zero" in meta.get("full_pattern", ""):
            found = True
            break
    assert found is True
