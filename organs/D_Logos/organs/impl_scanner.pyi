from dataclasses import dataclass, field
from pathlib import Path

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class BaseMembrane:
    metadata_path: Incomplete
    organ_name: Incomplete
    organ_id: str
    def __init__(self, metadata_path: str = "unknown") -> None: ...
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def call(self, *a: object, **kw: object) -> object: ...
    @property
    def status(self) -> object: ...
    @status.setter
    def status(self, v: object) -> None: ...

@dataclass
class CodeEntity:
    id: str
    entity_type: str
    name: str
    qualified_name: str
    source_file: Path
    line_number: int
    end_line: int | None = ...
    parameters: list[dict] = field(default_factory=list)
    return_type: str | None = ...
    decorators: list[str] = field(default_factory=list)
    base_classes: list[str] = field(default_factory=list)
    docstring: str | None = ...
    imports: list[str] = field(default_factory=list)
    calls: list[str] = field(default_factory=list)
    is_async: bool = ...
    is_abstract: bool = ...
    is_private: bool = ...
    status: str = ...

@dataclass
class ImplementationManifest:
    source_root: Path
    modules: list[CodeEntity]
    classes: list[CodeEntity]
    functions: list[CodeEntity]
    methods: list[CodeEntity]
    imports_map: dict[str, list[str]]

class ImplementationScanner(BaseMembrane):
    root: Incomplete
    entities: list[CodeEntity]
    manifest: ImplementationManifest | None
    def __init__(self, root: Path) -> None: ...
    def scan(
        self, include_patterns: list[str] = None, exclude_patterns: list[str] = None
    ) -> ImplementationManifest: ...
    def export_manifest(self, output_path: Path) -> None: ...
