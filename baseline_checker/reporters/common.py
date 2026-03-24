"""报告通用转换。"""

from __future__ import annotations

from dataclasses import asdict

import pandas as pd

from baseline_checker.constants import STATUS_ORDER
from baseline_checker.models.result_model import CheckResult


def results_to_dataframe(results: list[CheckResult]) -> pd.DataFrame:
    """结果列表转DataFrame。"""
    if not results:
        return pd.DataFrame(
            columns=[
                "device_name",
                "vendor",
                "rule_id",
                "rule_name",
                "severity",
                "status",
                "expected",
                "actual",
                "evidence",
                "message",
                "remediation",
            ]
        )

    return pd.DataFrame([asdict(item) for item in results])


def build_summary_dataframe(detail_df: pd.DataFrame) -> pd.DataFrame:
    """明细表聚合为汇总表。"""
    if detail_df.empty:
        return pd.DataFrame(columns=["device_name", "vendor", "status", "count"])

    summary = (
        detail_df.groupby(["device_name", "vendor", "status"], dropna=False)
        .size()
        .reset_index(name="count")
    )
    summary["status_order"] = summary["status"].apply(
        lambda x: STATUS_ORDER.index(x) if x in STATUS_ORDER else 999
    )
    summary = summary.sort_values(["device_name", "status_order", "status"])
    return summary.drop(columns=["status_order"])
