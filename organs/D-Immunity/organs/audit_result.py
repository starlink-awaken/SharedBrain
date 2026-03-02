from dataclasses import dataclass

@dataclass
class AuditResult:
    is_valid: bool
    error_msg: str
    layer: str
