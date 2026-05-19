from _typeshed import Incomplete

from .fact_graph import get_graph as get_graph

class MemoryArchiver:
    graph: Incomplete
    archive_dir: Incomplete
    def __init__(self, graph: object | None = None) -> None: ...
    def archive_consolidated(self) -> int: ...

global_archiver: Incomplete
