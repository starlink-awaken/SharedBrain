from .fact_graph import get_graph as get_graph
from _typeshed import Incomplete

class MemoryArchiver:
    graph: Incomplete
    archive_dir: Incomplete
    def __init__(self, graph=None) -> None: ...
    def archive_consolidated(self) -> int: ...

global_archiver: Incomplete
