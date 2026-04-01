import abc
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum

from _typeshed import Incomplete

class URing(Enum):
    R0 = "R0"
    R1 = "R1"
    R2 = "R2"
    R3 = "R3"
    R4 = "R4"
    R5 = "R5"

class DomainTier(Enum):
    SYS = "sys"
    L0 = "l0"
    L1 = "l1"
    L2 = "l2"
    L3 = "l3"
    L4 = "l4"

@dataclass(frozen=True)
class ParsedURI:
    ring: URing
    domain: DomainTier
    organ: str
    interface: str
    raw_uri: str
    normalized_uri: str
    @property
    def bos_uri(self) -> str: ...

@dataclass
class ValidationResult:
    is_valid: bool
    errors: list[str]
    warnings: list[str]
    @classmethod
    def success(cls) -> ValidationResult: ...
    @classmethod
    def failure(cls, errors: list[str], warnings: list[str] = None) -> ValidationResult: ...

class IURIParser(ABC, metaclass=abc.ABCMeta):
    @abstractmethod
    def parse(self, uri: str) -> ParsedURI: ...
    @abstractmethod
    def validate(self, uri: str) -> ValidationResult: ...
    @abstractmethod
    def normalize(self, uri: str) -> str: ...
    @abstractmethod
    def build(self, ring: str, domain: str, organ: str, interface: str) -> str: ...

class URIParser(IURIParser):
    URI_PATTERN: Incomplete
    ORGAN_MAX_LENGTH: int
    INTERFACE_MAX_LENGTH: int
    RESERVED_NAMES: Incomplete
    def __init__(self, schema_path: str | None = None) -> None: ...
    def parse(self, uri: str) -> ParsedURI: ...
    def validate(self, uri: str) -> ValidationResult: ...
    def normalize(self, uri: str) -> str: ...
    def build(self, ring: str, domain: str, organ: str, interface: str) -> str: ...
