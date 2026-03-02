from dataclasses import dataclass


@dataclass
class AuditResult:
    is_valid: bool
    error_msg: str
    layer: str

    def __str__(self) -> str:
        if self.is_valid:
            return f"✅ [{self.layer}] 语法检查通过"
        else:
            return f"❌ [{self.layer}] {self.error_msg}"
