"""contains 规则处理器。"""

from __future__ import annotations

from baseline_checker.constants import STATUS_FAIL, STATUS_PASS
from baseline_checker.models.config_model import DeviceConfig
from baseline_checker.models.result_model import CheckResult
from baseline_checker.models.rule_model import Rule


def check(rule: Rule, device: DeviceConfig) -> CheckResult:
    """检查配置是否包含指定文本。"""
    target = rule.match_content or ""
    passed = target in device.content

    return CheckResult(
        device_name=device.device_name,
        vendor=device.vendor,
        rule_id=rule.rule_id,
        rule_name=rule.rule_name,
        severity=rule.severity,
        status=STATUS_PASS if passed else STATUS_FAIL,
        expected=f"包含: {target}",
        actual="已包含" if passed else "未包含",
        evidence=target if passed else None,
        message="命中包含规则" if passed else "未命中包含规则",
        remediation=rule.remediation,
    )
