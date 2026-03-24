"""比较与类型转换工具。"""

from __future__ import annotations

import operator
from typing import Any, Optional

from baseline_checker.constants import SUPPORTED_COMPARE_OPERATORS


_OP_MAP = {
    "==": operator.eq,
    "!=": operator.ne,
    ">": operator.gt,
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
}


def cast_value(value: Optional[str], value_type: str) -> Any:
    """按目标类型转换值。"""
    if value is None:
        return None
    value = str(value).strip()
    if value_type == "int":
        return int(value)
    if value_type == "float":
        return float(value)
    return value


def compare_values(left: Any, operator_symbol: str, right: Any) -> bool:
    """执行比较运算。"""
    if operator_symbol not in SUPPORTED_COMPARE_OPERATORS:
        raise ValueError(f"不支持的比较运算符: {operator_symbol}")
    return bool(_OP_MAP[operator_symbol](left, right))
