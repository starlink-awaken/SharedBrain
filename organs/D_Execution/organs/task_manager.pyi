from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

class TaskManager(BaseMembrane):
    registry_path: Incomplete
    def __init__(self, root: str = "{{BOS_ROOT}}/") -> None: ...
    def create_task(self, task_name: str, intent: str, assigned_to: str = "@Prime") -> str: ...
    def commit_task_change(self, task_id: str, causality_id: str, description: str) -> bool: ...
    def finish_and_reflect(
        self, task_id: str, reflection_summary: str, next_iteration_proposal: str
    ) -> bool: ...

TM: Incomplete
