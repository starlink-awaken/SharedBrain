# ---
# domain: D-Execution
# layer: test
# status: active
# ---
from __future__ import annotations

import time

from organs.D_Execution.organs.engine.swarm_emergence import (
    AgentEvent,
    EmergentPattern,
    SwarmEmergenceMonitor,
)


class TestRecordEvent:
    def test_record_single(self):
        mon = SwarmEmergenceMonitor()
        mon.record_event(AgentEvent(agent_id="a1", event_type="compute"))
        assert mon.summary()["total_events"] == 1

    def test_record_multiple_agents(self):
        mon = SwarmEmergenceMonitor()
        mon.record_event(AgentEvent(agent_id="a1", event_type="compute"))
        mon.record_event(AgentEvent(agent_id="a2", event_type="compute"))
        assert mon.summary()["unique_agents"] == 2


class TestClustering:
    def test_detect_cluster(self):
        mon = SwarmEmergenceMonitor()
        for i in range(3):
            mon.record_event(AgentEvent(agent_id=f"a{i}", event_type="search"))
        patterns = mon.detect_clustering(min_cluster_size=2)
        assert len(patterns) >= 1
        assert patterns[0].pattern_type == "clustering"

    def test_no_cluster_below_threshold(self):
        mon = SwarmEmergenceMonitor()
        mon.record_event(AgentEvent(agent_id="a1", event_type="unique"))
        patterns = mon.detect_clustering(min_cluster_size=2)
        assert len(patterns) == 0


class TestSpecialization:
    def test_detect_specialist(self):
        mon = SwarmEmergenceMonitor()
        for _ in range(8):
            mon.record_event(AgentEvent(agent_id="a1", event_type="analysis"))
        mon.record_event(AgentEvent(agent_id="a1", event_type="other"))
        patterns = mon.detect_specialization()
        assert len(patterns) == 1
        assert patterns[0].confidence >= 0.7

    def test_no_specialization_diverse(self):
        mon = SwarmEmergenceMonitor()
        for t in ["a", "b", "c", "d"]:
            mon.record_event(AgentEvent(agent_id="a1", event_type=t))
        patterns = mon.detect_specialization()
        assert len(patterns) == 0


class TestCascade:
    def test_detect_cascade(self):
        mon = SwarmEmergenceMonitor()
        t = time.time()
        for i in range(4):
            mon.record_event(
                AgentEvent(agent_id=f"a{i}", event_type="react", timestamp=t + i * 0.1)
            )
        patterns = mon.detect_cascade(time_window=1.0)
        assert len(patterns) >= 1
        assert patterns[0].pattern_type == "cascade"

    def test_no_cascade_too_slow(self):
        mon = SwarmEmergenceMonitor()
        t = time.time()
        for i in range(3):
            mon.record_event(AgentEvent(agent_id=f"a{i}", event_type="x", timestamp=t + i * 10))
        patterns = mon.detect_cascade(time_window=0.5)
        assert len(patterns) == 0


class TestAgentProfile:
    def test_profile(self):
        mon = SwarmEmergenceMonitor()
        mon.record_event(AgentEvent(agent_id="a1", event_type="compute"))
        mon.record_event(AgentEvent(agent_id="a1", event_type="compute"))
        mon.record_event(AgentEvent(agent_id="a1", event_type="search"))
        profile = mon.get_agent_profile("a1")
        assert profile["total_events"] == 3
        assert profile["dominant_role"] == "compute"


class TestSummary:
    def test_summary_empty(self):
        mon = SwarmEmergenceMonitor()
        s = mon.summary()
        assert s["total_events"] == 0
        assert s["detected_patterns"] == 0


class TestDataclasses:
    def test_emergent_pattern_defaults(self):
        ep = EmergentPattern(pattern_id="x", pattern_type="test")
        assert ep.confidence == 0.0
        assert ep.observations == 1

    def test_agent_event_defaults(self):
        ae = AgentEvent(agent_id="a", event_type="t")
        assert ae.timestamp > 0
        assert ae.data == {}
