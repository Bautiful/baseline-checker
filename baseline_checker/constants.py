"""项目常量定义。"""

from __future__ import annotations

SUPPORTED_RULE_TYPES = {
    "contains",
    "not_contains",
    "regex_exists",
    "regex_not_exists",
    "regex_capture_compare",
    "block_contains",
}

SUPPORTED_VENDORS = {"all", "huawei", "h3c", "cisco", "unknown"}

STATUS_PASS = "PASS"
STATUS_FAIL = "FAIL"
STATUS_SKIP = "SKIP"
STATUS_ERROR = "ERROR"
STATUS_ORDER = (STATUS_PASS, STATUS_FAIL, STATUS_SKIP, STATUS_ERROR)

SUPPORTED_VALUE_TYPES = {"str", "int", "float"}
SUPPORTED_COMPARE_OPERATORS = {"==", "!=", ">", ">=", "<", "<="}

DEFAULT_RULE_SHEET = "baseline_rules"
DEFAULT_OUTPUT_DIR = "output"

DEFAULT_CONFIG_EXTENSIONS = (".log", ".txt", ".cfg", ".conf")
DEFAULT_READ_ENCODINGS = ("utf-8", "gb18030", "gbk", "utf-16")
