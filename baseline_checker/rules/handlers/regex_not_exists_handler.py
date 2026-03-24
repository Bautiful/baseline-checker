"""regex_not_exists 规则处理器。"""

from __future__ import annotations

import re

from baseline_checker.constants import STATUS_FAIL, STATUS_PASS
from baseline_checker.models.config_model import DeviceConfig
from baseline_checker.models.result_model import CheckResult
from baseline_checker.models.rule_model import Rule


def check(rule: Rule, device: DeviceConfig) -> CheckResult:
    """检查正则是否不存在。"""
    pattern = rule.regex_pattern or ""
    match = re.search(pattern, device.content)
    passed = match is None
    evidence = None if passed else (match.group(0)[:200] if match else None)

    return CheckResult(
        device_name=device.device_name,
        vendor=device.vendor,
        rule_id=rule.rule_id,
        rule_name=rule.rule_name,
        severity=rule.severity,
        status=STATUS_PASS if passed else STATUS_FAIL,
        expected=f"正则不存在: {pattern}",
        actual="未命中" if passed else "已命中",
        evidence=evidence,
        message="命中正则不存在规则" if passed else "违反正则不存在规则",
        remediation=rule.remediation,
    )
