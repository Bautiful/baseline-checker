"""项目命令行入口。"""

from __future__ import annotations

import sys

from baseline_checker.cli import build_parser
from baseline_checker.app import run


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        run(args)
    except Exception as exc:  # noqa: BLE001
        print(f"[ERROR] {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
