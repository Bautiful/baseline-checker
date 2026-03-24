"""基线规则模型。"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, Set


@dataclass
class Rule:
    """单条基线规则。"""

    rule_id: str
    rule_name: str
    enabled: bool
    vendor_scope: Set[str]
    severity: str
    rule_type: str

    target_scope: str = "global"
    match_content: Optional[str] = None
    regex_pattern: Optional[str] = None
    block_start_regex: Optional[str] = None
    block_end_regex: Optional[str] = None
    capture_regex: Optional[str] = None
    capture_group: int = 1
    compare_operator: Optional[str] = None
    expected_value: Optional[str] = None
    value_type: str = "str"
    description: Optional[str] = None
    remediation: Optional[str] = None
    raw: dict = field(default_factory=dict)

    def match_vendor(self, vendor: str) -> bool:
        """判断规则是否适用于当前厂商。"""
        return "all" in self.vendor_scope or vendor in self.vendor_scope
