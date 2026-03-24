"""规则引擎。"""

from __future__ import annotations

from baseline_checker.constants import STATUS_ERROR, STATUS_SKIP
from baseline_checker.models.config_model import DeviceConfig
from baseline_checker.models.result_model import CheckResult
from baseline_checker.models.rule_model import Rule
from baseline_checker.rules.registry import get_handler


def _skip_result(device: DeviceConfig, rule: Rule, reason: str) -> CheckResult:
    return CheckResult(
        device_name=device.device_name,
        vendor=device.vendor,
        rule_id=rule.rule_id,
        rule_name=rule.rule_name,
        severity=rule.severity,
        status=STATUS_SKIP,
        message=reason,
        remediation=rule.remediation,
    )


def _error_result(device: DeviceConfig, rule: Rule, reason: str) -> CheckResult:
    return CheckResult(
        device_name=device.device_name,
        vendor=device.vendor,
        rule_id=rule.rule_id,
        rule_name=rule.rule_name,
        severity=rule.severity,
        status=STATUS_ERROR,
        message=reason,
        remediation=rule.remediation,
    )


def run_checks(rules: list[Rule], device_configs: list[DeviceConfig]) -> list[CheckResult]:
    """执行所有设备的基线检查。"""
    results: list[CheckResult] = []

    for device in device_configs:
        for rule in rules:
            if not rule.enabled:
                continue

            if not rule.match_vendor(device.vendor):
                results.append(_skip_result(device, rule, "规则不适用于该厂商"))
                continue

            try:
                handler = get_handler(rule.rule_type)
                result = handler(rule, device)
            except Exception as exc:  # noqa: BLE001
                result = _error_result(device, rule, f"规则执行异常: {exc}")

            results.append(result)

    return results
