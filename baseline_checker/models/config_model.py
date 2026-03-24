"""设备配置模型。"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class DeviceConfig:
    """单台设备配置文本。"""

    file_path: str
    device_name: str
    vendor: str
    content: str
    encoding: str = "utf-8"
