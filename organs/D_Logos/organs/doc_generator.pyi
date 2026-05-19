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
class ParsedEntity:
    name: str
    type: str
    lineno: int
    docstring: str | None = ...
    parameters: list[dict] = field(default_factory=list)
    returns: str | None = ...
    decorators: list[str] = field(default_factory=list)
    bases: list[str] = field(default_factory=list)
    methods: list[ParsedEntity] = field(default_factory=list)

@dataclass
class ParsedModule:
    path: Path
    name: str
    imports: list[str] = field(default_factory=list)
    from_imports: list[dict] = field(default_factory=list)
    classes: list[ParsedEntity] = field(default_factory=list)
    functions: list[ParsedEntity] = field(default_factory=list)

class DocGenerator(BaseMembrane):
    root_dir: Incomplete
    def __init__(self, root_dir: Path | None = None) -> None: ...
    def parse_file(self, file_path: str | Path) -> ParsedModule: ...
    def parse_directory(self, dir_path: str | Path) -> list[ParsedModule]: ...
    def generate_api_reference(self, modules: list[ParsedModule]) -> str: ...
    def generate_code_structure(self, modules: list[ParsedModule]) -> str: ...
    def generate_document(
        self, source: str | Path | list[ParsedModule], template: str = "api_reference"
    ) -> str: ...
    def bump_updated(self, doc_path: Path) -> bool: ...

def generate_doc(source: str | Path, template: str = "api_reference") -> str: ...
