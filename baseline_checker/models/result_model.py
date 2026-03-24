"""检查结果模型。"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class CheckResult:
    """单条规则检查结果。"""

    device_name: str
    vendor: str
    rule_id: str
    rule_name: str
    severity: str
    status: str

    expected: Optional[str] = None
    actual: Optional[str] = None
    evidence: Optional[str] = None
    message: Optional[str] = None
    remediation: Optional[str] = None
