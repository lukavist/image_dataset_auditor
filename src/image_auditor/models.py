from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

FindingSeverity = Literal["warning", "error"]

@dataclass
class QualityFinding:
    rule: str
    severity: FindingSeverity
    message: str

@dataclass
class ImageInspectionResult:
    file_path: Path
    file_name: str
    image_format: str | None
    width: int | None
    height: int | None
    is_valid: bool
    error: str | None
    findings: list[QualityFinding] = field(default_factory=list)
    