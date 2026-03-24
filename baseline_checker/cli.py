"""CLI 参数定义。"""

from __future__ import annotations

import argparse

from baseline_checker import __version__
from baseline_checker.constants import DEFAULT_OUTPUT_DIR, DEFAULT_RULE_SHEET


def build_parser() -> argparse.ArgumentParser:
    """构建参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="baseline-checker",
        description="网络设备基线配置检查工具（CLI）",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    parser.add_argument(
        "--rules-excel",
        dest="rules_excel",
        help="基线规则 Excel 文件路径",
    )
    parser.add_argument(
        "--sheet",
        default=DEFAULT_RULE_SHEET,
        help=f"规则 sheet 名称，默认: {DEFAULT_RULE_SHEET}",
    )
    parser.add_argument(
        "--configs",
        help="配置文件或目录路径",
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="当 --configs 为目录时，递归读取配置文件",
    )
    parser.add_argument(
        "--output-dir",
        default=DEFAULT_OUTPUT_DIR,
        help=f"报告输出目录，默认: {DEFAULT_OUTPUT_DIR}",
    )
    parser.add_argument(
        "--init-template",
        help="生成基线模板 Excel 到指定路径后退出",
    )

    return parser
