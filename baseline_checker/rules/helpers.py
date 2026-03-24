"""规则处理通用辅助。"""

from __future__ import annotations

import re
from typing import Iterator, Optional


def iter_blocks(
    content: str,
    block_start_regex: str,
    block_end_regex: Optional[str] = None,
) -> Iterator[str]:
    """按起止正则迭代块内容。"""
    start_pattern = re.compile(block_start_regex)
    end_pattern = re.compile(block_end_regex) if block_end_regex else None

    lines = content.splitlines()
    n = len(lines)
    i = 0
    while i < n:
        line = lines[i]
        if not start_pattern.search(line):
            i += 1
            continue

        block = [line]
        j = i + 1
        while j < n:
            current_line = lines[j]

            if start_pattern.search(current_line):
                break

            if end_pattern and end_pattern.search(current_line):
                block.append(current_line)
                j += 1
                break

            block.append(current_line)
            j += 1

        yield "\n".join(block)
        i = j
