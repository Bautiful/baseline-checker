"""CSV 报告输出。"""

from __future__ import annotations

from pathlib import Path

from baseline_checker.models.result_model import CheckResult
from baseline_checker.reporters.common import build_summary_dataframe, results_to_dataframe


def write_summary_csv(results: list[CheckResult], output_path: Path) -> None:
    """输出汇总 CSV。"""
    detail_df = results_to_dataframe(results)
    summary_df = build_summary_dataframe(detail_df)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    summary_df.to_csv(output_path, index=False, encoding="utf-8-sig")
