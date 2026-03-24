"""配置文件加载。"""

from __future__ import annotations

from pathlib import Path

from baseline_checker.models.config_model import DeviceConfig
from baseline_checker.parsers.vendor_detector import detect_vendor
from baseline_checker.utils.file_utils import (
    collect_config_files,
    normalize_text,
    read_text_auto_encoding,
)


def _device_name_from_path(path: Path, content: str) -> str:
    """从文件名或配置内容提取设备名。"""
    stem = path.stem
    if stem:
        return stem

    for line in content.splitlines():
        line = line.strip()
        if line.lower().startswith("sysname "):
            return line.split(maxsplit=1)[-1]
        if line.lower().startswith("hostname "):
            return line.split(maxsplit=1)[-1]
    return path.name


def load_device_configs(config_path: str, recursive: bool = False) -> list[DeviceConfig]:
    """加载配置文件列表。"""
    if not config_path:
        raise ValueError("缺少参数: --configs")

    files = collect_config_files(config_path, recursive=recursive)
    if not files:
        raise FileNotFoundError(f"未发现配置文件: {config_path}")

    device_configs: list[DeviceConfig] = []
    for fp in files:
        text, encoding = read_text_auto_encoding(fp)
        normalized = normalize_text(text)
        vendor = detect_vendor(normalized)
        device_name = _device_name_from_path(fp, normalized)
        device_configs.append(
            DeviceConfig(
                file_path=str(fp),
                device_name=device_name,
                vendor=vendor,
                content=normalized,
                encoding=encoding,
            )
        )

    return device_configs
