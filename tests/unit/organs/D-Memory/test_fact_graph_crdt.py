import json

from organs.D_Memory.organs.fact_graph import FactGraph


def test_fact_graph_crdt_vector_clock_merge(tmp_path, monkeypatch):
    """验证 FactGraph 的 CRDT Vector Clock 合并逻辑。"""
    monkeypatch.setenv("BOS_NODE_ID", "node_A")
    db_path = str(tmp_path / "test_crdt.db")
    graph = FactGraph(db_path=db_path)

    # 模拟 Node A 写入
    graph.add_facts([("A", "knows", "B", {"vector_clock": '{"node_A": 1}'})])

    # 获取写入后的结果
    res1 = graph.query("A", "knows", "B")[0]
    vc1 = json.loads(res1["vector_clock"])
    assert "node_A" in vc1
    lamport1 = res1["lamport_clock"]

    # 模拟 Node B 并发写入 (相同的 Lamport Clock，但 Node B 声誉或优先级导致它胜利或合并)
    graph.add_facts(
        [
            (
                "A",
                "knows",
                "B",
                {
                    "vector_clock": '{"node_B": 1}',
                    "lamport_clock": lamport1,
                    "source_node_id": "node_B",
                },
            )
        ],
        _remote_sync=True,
    )

    res2 = graph.query("A", "knows", "B")[0]
    vc2 = json.loads(res2["vector_clock"])

    # 验证 Vector Clock 已合并
    assert "node_A" in vc2 and "node_B" in vc2
    assert vc2["node_A"] >= 1
    assert vc2["node_B"] >= 1
