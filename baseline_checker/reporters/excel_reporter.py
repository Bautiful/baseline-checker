"""Excel 报告输出。"""

from __future__ import annotations

from pathlib import Path

from baseline_checker.constants import STATUS_FAIL
from baseline_checker.models.result_model import CheckResult
from baseline_checker.reporters.common import build_summary_dataframe, results_to_dataframe


def write_detail_excel(results: list[CheckResult], output_path: Path) -> None:
    """输出明细 Excel。"""
    detail_df = results_to_dataframe(results)
    summary_df = build_summary_dataframe(detail_df)
    failed_df = detail_df[detail_df["status"] == STATUS_FAIL] if not detail_df.empty else detail_df

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        summary_df.to_excel(writer, sheet_name="Summary", index=False)
        detail_df.to_excel(writer, sheet_name="Details", index=False)
        failed_df.to_excel(writer, sheet_name="FailedOnly", index=False)


# 延迟导入，避免模块导入顺序问题
import pandas as pd  # noqa: E402
