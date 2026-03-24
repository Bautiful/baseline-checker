"""文件读取相关工具。"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Optional, Tuple

from baseline_checker.constants import DEFAULT_CONFIG_EXTENSIONS, DEFAULT_READ_ENCODINGS


def collect_config_files(path_str: str, recursive: bool = False) -> list[Path]:
    """收集配置文件路径列表。"""
    path = Path(path_str)
    if not path.exists():
        raise FileNotFoundError(f"路径不存在: {path}")

    if path.is_file():
        return [path]

    pattern = "**/*" if recursive else "*"
    files: list[Path] = []
    for candidate in path.glob(pattern):
        if candidate.is_file() and candidate.suffix.lower() in DEFAULT_CONFIG_EXTENSIONS:
            files.append(candidate)
    return sorted(files)


def read_text_auto_encoding(
    file_path: Path,
    encodings: Iterable[str] = DEFAULT_READ_ENCODINGS,
) -> Tuple[str, str]:
    """按候选编码顺序读取文本。"""
    last_error: Optional[Exception] = None
    for enc in encodings:
        try:
            return file_path.read_text(encoding=enc), enc
        except UnicodeDecodeError as exc:
            last_error = exc
            continue

    if last_error:
        raise UnicodeDecodeError(
            "unknown",
            b"",
            0,
            1,
            f"无法解码文件: {file_path}, 已尝试编码: {list(encodings)}",
        ) from last_error

    raise ValueError(f"未配置可用编码: {file_path}")


def normalize_text(text: str) -> str:
    """统一换行符，保留空格结构。"""
    return text.replace("\r\n", "\n").replace("\r", "\n")
