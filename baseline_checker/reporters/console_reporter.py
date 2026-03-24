"""控制台报告输出。"""

from __future__ import annotations

from collections import Counter

from baseline_checker.constants import STATUS_ORDER
from baseline_checker.models.result_model import CheckResult


def print_summary(results: list[CheckResult]) -> None:
    """打印汇总信息。"""
    total = len(results)
    counter = Counter(item.status for item in results)

    print("\n========== 基线检查汇总 ==========")
    print(f"总检查项: {total}")
    for status in STATUS_ORDER:
        print(f"{status:>5}: {counter.get(status, 0)}")
    print("=================================\n")
