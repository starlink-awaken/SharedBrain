import json
import sys
from pathlib import Path

# Add the hive system to path
sys.path.insert(0, str(Path(__file__).parent.parent / "08-infrastructure" / "02-systems" / "hive"))

from telemetry import TelemetryAggregator


def test_telemetry_aggregator():
    aggregator = TelemetryAggregator()

    # Test TASK_CREATED
    aggregator.handle_event(
        {"intent": "TASK_CREATED", "payload": {"task_id": "task-1", "priority": 2}}
    )

    # Test AGENT_ASSIGNED
    aggregator.handle_event(
        {"intent": "AGENT_ASSIGNED", "sender": "agent-A", "payload": {"task_id": "task-1"}}
    )

    state_json = aggregator.get_state_graph()
    state = json.loads(state_json)

    assert len(state["nodes"]) == 2
    assert len(state["edges"]) == 1
    assert state["edges"][0]["source"] == "agent-A"
    assert state["edges"][0]["target"] == "task-1"
