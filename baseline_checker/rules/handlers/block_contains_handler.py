"""block_contains 规则处理器。"""

from __future__ import annotations

from baseline_checker.constants import STATUS_FAIL, STATUS_PASS
from baseline_checker.models.config_model import DeviceConfig
from baseline_checker.models.result_model import CheckResult
from baseline_checker.models.rule_model import Rule
from baseline_checker.rules.helpers import iter_blocks


def check(rule: Rule, device: DeviceConfig) -> CheckResult:
    """检查匹配块内是否包含指定文本。"""
    target = rule.match_content or ""
    start_regex = rule.block_start_regex or ""
    end_regex = rule.block_end_regex

    blocks = list(iter_blocks(device.content, start_regex, end_regex))
    if not blocks:
        return CheckResult(
            device_name=device.device_name,
            vendor=device.vendor,
            rule_id=rule.rule_id,
            rule_name=rule.rule_name,
            severity=rule.severity,
            status=STATUS_FAIL,
            expected=f"块内包含: {target}",
            actual="未找到匹配块",
            message="block_start_regex 未匹配到块",
            remediation=rule.remediation,
        )

    missing_indices: list[int] = []
    for idx, block in enumerate(blocks, start=1):
        if target not in block:
            missing_indices.append(idx)

    passed = len(missing_indices) == 0
    evidence = None
    if not passed:
        evidence = f"缺失块序号: {','.join(map(str, missing_indices[:20]))}"

    return CheckResult(
        device_name=device.device_name,
        vendor=device.vendor,
        rule_id=rule.rule_id,
        rule_name=rule.rule_name,
        severity=rule.severity,
        status=STATUS_PASS if passed else STATUS_FAIL,
        expected=f"块内包含: {target}",
        actual="全部块已包含" if passed else "存在缺失块",
        evidence=evidence,
        message="block_contains通过" if passed else "block_contains不通过",
        remediation=rule.remediation,
    )
