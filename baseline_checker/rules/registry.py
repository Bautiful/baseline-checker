"""规则处理器注册表。"""

from __future__ import annotations

from typing import Callable

from baseline_checker.models.config_model import DeviceConfig
from baseline_checker.models.result_model import CheckResult
from baseline_checker.models.rule_model import Rule
from baseline_checker.rules.handlers import (
    block_contains_handler,
    contains_handler,
    not_contains_handler,
    regex_capture_compare_handler,
    regex_exists_handler,
    regex_not_exists_handler,
)

RuleHandler = Callable[[Rule, DeviceConfig], CheckResult]


HANDLERS: dict[str, RuleHandler] = {
    "contains": contains_handler.check,
    "not_contains": not_contains_handler.check,
    "regex_exists": regex_exists_handler.check,
    "regex_not_exists": regex_not_exists_handler.check,
    "regex_capture_compare": regex_capture_compare_handler.check,
    "block_contains": block_contains_handler.check,
}


def get_handler(rule_type: str) -> RuleHandler:
    """按规则类型获取处理器。"""
    if rule_type not in HANDLERS:
        raise KeyError(f"未注册的规则类型: {rule_type}")
    return HANDLERS[rule_type]
