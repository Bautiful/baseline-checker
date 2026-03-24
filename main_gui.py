"""GUI 启动入口。"""

from __future__ import annotations

import sys

from baseline_checker.gui import start_gui


def main() -> None:
    """启动图形界面。"""
    try:
        start_gui()
    except Exception as exc:  # noqa: BLE001
        print(f"[ERROR] {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
