from _typeshed import Incomplete

BaseMembrane = object

class Phagocyte:
    agent_id: Incomplete
    config: Incomplete
    toolkit: Incomplete
    def __init__(self, agent_id: str = "@Sage") -> None: ...
    def ingest_legacy_dir(self, legacy_dir_rel) -> None: ...
    def digest_file(self, file_path) -> None: ...

Cell: Incomplete
