"""Excel 基线规则加载。"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

import pandas as pd

from baseline_checker.constants import (
    DEFAULT_RULE_SHEET,
    SUPPORTED_COMPARE_OPERATORS,
    SUPPORTED_RULE_TYPES,
    SUPPORTED_VALUE_TYPES,
    SUPPORTED_VENDORS,
)
from baseline_checker.models.rule_model import Rule


BASELINE_COLUMNS = [
    "rule_id",
    "rule_name",
    "enabled",
    "vendor_scope",
    "severity",
    "rule_type",
    "target_scope",
    "match_content",
    "regex_pattern",
    "block_start_regex",
    "block_end_regex",
    "capture_regex",
    "capture_group",
    "compare_operator",
    "expected_value",
    "value_type",
    "description",
    "remediation",
]


def _normalize_cell(value: Any) -> Optional[str]:
    """规范化单元格值。"""
    if value is None or pd.isna(value):
        return None

    if isinstance(value, str):
        text = value.strip()
        return text or None

    if isinstance(value, float) and value.is_integer():
        return str(int(value))

    return str(value).strip()


def _parse_enabled(value: Optional[str]) -> bool:
    """解析 enabled 字段。"""
    if value is None:
        return False
    return value.strip().lower() in {"1", "true", "yes", "y"}


def _parse_vendor_scope(value: Optional[str], row_no: int) -> Set[str]:
    """解析 vendor_scope 字段。"""
    if not value:
        return {"all"}

    tokens = [
        item.strip().lower()
        for item in re.split(r"[,，|\s]+", value)
        if item and item.strip()
    ]
    if not tokens:
        return {"all"}

    invalid = [item for item in tokens if item not in SUPPORTED_VENDORS]
    if invalid:
        raise ValueError(f"第 {row_no} 行 vendor_scope 非法值: {invalid}")

    return set(tokens)


def _require_fields(row: Dict[str, Optional[str]], row_no: int, fields: List[str]) -> None:
    """校验必填字段。"""
    missing = [field for field in fields if not row.get(field)]
    if missing:
        raise ValueError(f"第 {row_no} 行缺少必填字段: {missing}")


def _validate_rule_row(row: Dict[str, Optional[str]], row_no: int) -> None:
    """校验规则行数据。"""
    _require_fields(row, row_no, ["rule_id", "rule_name", "rule_type", "severity"])

    rule_type = str(row["rule_type"]).strip().lower()
    if rule_type not in SUPPORTED_RULE_TYPES:
        raise ValueError(f"第 {row_no} 行 rule_type 不支持: {rule_type}")

    conditional_required: dict[str, list[str]] = {
        "contains": ["match_content"],
        "not_contains": ["match_content"],
        "regex_exists": ["regex_pattern"],
        "regex_not_exists": ["regex_pattern"],
        "regex_capture_compare": ["capture_regex", "compare_operator", "expected_value"],
        "block_contains": ["block_start_regex", "match_content"],
    }
    _require_fields(row, row_no, conditional_required[rule_type])

    if rule_type == "regex_capture_compare":
        compare_operator = (row.get("compare_operator") or "").strip()
        if compare_operator not in SUPPORTED_COMPARE_OPERATORS:
            raise ValueError(f"第 {row_no} 行 compare_operator 非法: {compare_operator}")

        value_type = (row.get("value_type") or "str").strip().lower()
        if value_type not in SUPPORTED_VALUE_TYPES:
            raise ValueError(f"第 {row_no} 行 value_type 非法: {value_type}")


def _parse_capture_group(value: Optional[str]) -> int:
    """解析 capture_group。"""
    if not value:
        return 1
    return int(value)


def load_rules_from_excel(excel_path: str, sheet_name: str = DEFAULT_RULE_SHEET) -> list[Rule]:
    """从 Excel 中加载规则。"""
    if not excel_path:
        raise ValueError("缺少参数: --rules-excel")

    path = Path(excel_path)
    if not path.exists():
        raise FileNotFoundError(f"规则文件不存在: {path}")

    dataframe = pd.read_excel(path, sheet_name=sheet_name, engine="openpyxl")
    if dataframe.empty:
        return []

    dataframe.columns = [str(col).strip().lower() for col in dataframe.columns]

    rules: list[Rule] = []
    for index, row in dataframe.iterrows():
        row_no = index + 2
        normalized_row = {
            str(k).strip().lower(): _normalize_cell(v) for k, v in row.to_dict().items()
        }

        enabled = _parse_enabled(normalized_row.get("enabled") or "1")
        if not enabled:
            continue

        _validate_rule_row(normalized_row, row_no)
        vendor_scope = _parse_vendor_scope(normalized_row.get("vendor_scope"), row_no)

        rules.append(
            Rule(
                rule_id=normalized_row["rule_id"] or "",
                rule_name=normalized_row["rule_name"] or "",
                enabled=enabled,
                vendor_scope=vendor_scope,
                severity=normalized_row["severity"] or "medium",
                rule_type=(normalized_row["rule_type"] or "").lower(),
                target_scope=normalized_row.get("target_scope") or "global",
                match_content=normalized_row.get("match_content"),
                regex_pattern=normalized_row.get("regex_pattern"),
                block_start_regex=normalized_row.get("block_start_regex"),
                block_end_regex=normalized_row.get("block_end_regex"),
                capture_regex=normalized_row.get("capture_regex"),
                capture_group=_parse_capture_group(normalized_row.get("capture_group")),
                compare_operator=normalized_row.get("compare_operator"),
                expected_value=normalized_row.get("expected_value"),
                value_type=(normalized_row.get("value_type") or "str").lower(),
                description=normalized_row.get("description"),
                remediation=normalized_row.get("remediation"),
                raw=normalized_row,
            )
        )

    return rules


def create_baseline_template(output_path: Path) -> None:
    """创建基线规则模板。"""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows = [
        {
            "rule_id": "BR-001",
            "rule_name": "开启SSH服务",
            "enabled": "1",
            "vendor_scope": "huawei,h3c",
            "severity": "high",
            "rule_type": "contains",
            "target_scope": "global",
            "match_content": "stelnet server enable",
            "description": "设备应开启SSH管理",
            "remediation": "启用stelnet server enable",
        },
        {
            "rule_id": "BR-002",
            "rule_name": "Cisco开启密码加密",
            "enabled": "1",
            "vendor_scope": "cisco",
            "severity": "high",
            "rule_type": "regex_exists",
            "target_scope": "global",
            "regex_pattern": "(?mi)^service password-encryption\\s*$",
            "description": "启用密码加密",
            "remediation": "配置service password-encryption",
        },
        {
            "rule_id": "BR-003",
            "rule_name": "禁止Telnet",
            "enabled": "1",
            "vendor_scope": "all",
            "severity": "critical",
            "rule_type": "regex_not_exists",
            "target_scope": "global",
            "regex_pattern": "(?mi)^\\s*telnet server enable\\s*$|^\\s*transport input\\s+.*\\btelnet\\b",
            "description": "禁止明文Telnet",
            "remediation": "移除Telnet，仅保留SSH",
        },
        {
            "rule_id": "BR-004",
            "rule_name": "Cisco VTY超时<=10分钟",
            "enabled": "1",
            "vendor_scope": "cisco",
            "severity": "medium",
            "rule_type": "regex_capture_compare",
            "target_scope": "global",
            "capture_regex": "(?ms)^line vty[\\s\\S]*?^\\s*exec-timeout\\s+(\\d+)",
            "capture_group": "1",
            "compare_operator": "<=",
            "expected_value": "10",
            "value_type": "int",
            "description": "VTY空闲超时时间不超过10分钟",
            "remediation": "配置 exec-timeout 10 0",
        },
        {
            "rule_id": "BR-005",
            "rule_name": "接口块必须包含description",
            "enabled": "1",
            "vendor_scope": "all",
            "severity": "low",
            "rule_type": "block_contains",
            "target_scope": "block",
            "block_start_regex": "(?mi)^interface\\s+\\S+",
            "block_end_regex": "(?mi)^(?:!|#)\\s*$",
            "match_content": "description",
            "description": "接口需有描述信息",
            "remediation": "在接口下配置description",
        },
    ]

    dataframe = pd.DataFrame(rows)
    for col in BASELINE_COLUMNS:
        if col not in dataframe.columns:
            dataframe[col] = None
    dataframe = dataframe[BASELINE_COLUMNS]

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        dataframe.to_excel(writer, sheet_name=DEFAULT_RULE_SHEET, index=False)
