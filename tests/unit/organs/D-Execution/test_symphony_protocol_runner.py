from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator


def test_orchestrator_builds_cached_symphony_runner() -> None:
    orchestrator = ArterialOrchestrator.__new__(ArterialOrchestrator)

    first = orchestrator._get_symphony_runner()
    second = orchestrator._get_symphony_runner()

    assert first is second
    assert first._orchestrator is orchestrator
