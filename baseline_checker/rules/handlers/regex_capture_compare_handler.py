"""regex_capture_compare 规则处理器。"""

from __future__ import annotations

import re

from baseline_checker.constants import STATUS_ERROR, STATUS_FAIL, STATUS_PASS
from baseline_checker.models.config_model import DeviceConfig
from baseline_checker.models.result_model import CheckResult
from baseline_checker.models.rule_model import Rule
from baseline_checker.utils.compare_utils import cast_value, compare_values


def check(rule: Rule, device: DeviceConfig) -> CheckResult:
    """捕获并比较值。"""
    pattern = rule.capture_regex or ""
    match = re.search(pattern, device.content)
    if not match:
        return CheckResult(
            device_name=device.device_name,
            vendor=device.vendor,
            rule_id=rule.rule_id,
            rule_name=rule.rule_name,
            severity=rule.severity,
            status=STATUS_FAIL,
            expected=f"捕获后比较: {rule.compare_operator} {rule.expected_value}",
            actual="未捕获到值",
            message="未命中capture_regex",
            remediation=rule.remediation,
        )

    try:
        captured = match.group(rule.capture_group)
        left = cast_value(captured, rule.value_type)
        right = cast_value(rule.expected_value, rule.value_type)
        passed = compare_values(left, rule.compare_operator or "==", right)
    except Exception as exc:  # noqa: BLE001
        return CheckResult(
            device_name=device.device_name,
            vendor=device.vendor,
            rule_id=rule.rule_id,
            rule_name=rule.rule_name,
            severity=rule.severity,
            status=STATUS_ERROR,
            expected=f"{rule.compare_operator} {rule.expected_value}",
            actual="计算异常",
            evidence=str(exc),
            message="capture_compare执行失败",
            remediation=rule.remediation,
        )

    return CheckResult(
        device_name=device.device_name,
        vendor=device.vendor,
        rule_id=rule.rule_id,
        rule_name=rule.rule_name,
        severity=rule.severity,
        status=STATUS_PASS if passed else STATUS_FAIL,
        expected=f"{rule.compare_operator} {rule.expected_value}",
        actual=str(captured),
        evidence=match.group(0)[:200],
        message="capture_compare通过" if passed else "capture_compare不通过",
        remediation=rule.remediation,
    )
