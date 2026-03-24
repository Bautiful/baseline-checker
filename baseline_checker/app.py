"""应用编排入口。"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

from baseline_checker.constants import DEFAULT_OUTPUT_DIR, DEFAULT_RULE_SHEET, STATUS_ORDER
from baseline_checker.loaders.config_loader import load_device_configs
from baseline_checker.loaders.excel_loader import (
    create_baseline_template,
    load_rules_from_excel,
)
from baseline_checker.models.result_model import CheckResult
from baseline_checker.reporters.console_reporter import print_summary
from baseline_checker.reporters.csv_reporter import write_summary_csv
from baseline_checker.reporters.excel_reporter import write_detail_excel
from baseline_checker.rules.engine import run_checks


@dataclass
class CheckRunOutput:
    """单次检查执行产物。"""

    results: List[CheckResult]
    summary_counts: Dict[str, int]
    summary_path: Path
    detail_path: Path


def _build_status_counts(results: List[CheckResult]) -> Dict[str, int]:
    """统计结果状态数量。"""
    counter = Counter(item.status for item in results)
    output = {"TOTAL": len(results)}
    for status in STATUS_ORDER:
        output[status] = counter.get(status, 0)
    return output


def create_template(template_path: str) -> Path:
    """创建规则模板并返回路径。"""
    output_path = Path(template_path)
    create_baseline_template(output_path)
    return output_path


def execute_check(
    rules_excel: str,
    configs: str,
    sheet: str = DEFAULT_RULE_SHEET,
    recursive: bool = False,
    output_dir: str = DEFAULT_OUTPUT_DIR,
) -> CheckRunOutput:
    """执行检查并输出报告。"""
    rules = load_rules_from_excel(rules_excel, sheet_name=sheet)
    device_configs = load_device_configs(configs, recursive=recursive)
    results = run_checks(rules=rules, device_configs=device_configs)

    output_dir_path = Path(output_dir or DEFAULT_OUTPUT_DIR)
    output_dir_path.mkdir(parents=True, exist_ok=True)

    summary_path = output_dir_path / "summary.csv"
    detail_path = output_dir_path / "detail.xlsx"

    write_summary_csv(results, summary_path)
    write_detail_excel(results, detail_path)

    return CheckRunOutput(
        results=results,
        summary_counts=_build_status_counts(results),
        summary_path=summary_path,
        detail_path=detail_path,
    )


def run(args) -> None:
    """运行命令行任务。"""
    if getattr(args, "init_template", False):
        output_path = create_template(args.init_template)
        print(f"[OK] 已生成模板: {output_path}")
        return

    output = execute_check(
        rules_excel=args.rules_excel,
        configs=args.configs,
        sheet=args.sheet,
        recursive=bool(args.recursive),
        output_dir=args.output_dir or DEFAULT_OUTPUT_DIR,
    )
    print_summary(output.results)

    print(f"[OK] 已输出 summary: {output.summary_path}")
    print(f"[OK] 已输出 detail : {output.detail_path}")
