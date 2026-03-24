"""厂商识别。"""

from __future__ import annotations


def detect_vendor(config_text: str) -> str:
    """根据配置内容粗略识别厂商。"""
    text = config_text.lower()

    cisco_hits = [
        "service password-encryption",
        "line vty",
        "hostname ",
        "enable secret",
    ]
    huawei_hits = [
        "stelnet server enable",
        "user-interface vty",
        "sysname ",
        "undo ",
    ]
    h3c_hits = [
        "telnet server enable",
        "line vty",
        "sysname ",
        "password-recovery",
    ]

    cisco_score = sum(1 for item in cisco_hits if item in text)
    huawei_score = sum(1 for item in huawei_hits if item in text)
    h3c_score = sum(1 for item in h3c_hits if item in text)

    best = max(
        ("cisco", cisco_score),
        ("huawei", huawei_score),
        ("h3c", h3c_score),
        key=lambda x: x[1],
    )

    if best[1] == 0:
        return "unknown"
    return best[0]
