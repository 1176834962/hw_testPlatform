"""图像模板定位（OpenCV 灰度匹配）。"""

from __future__ import annotations

import re
from typing import Optional

IMAGE_PATTERN = re.compile(r"^image:(.+)$", re.IGNORECASE)


def build_image_locator(name: str) -> str:
    label = (name or "element").strip() or "element"
    return f"image:{label}"


def parse_image_locator(locator: str) -> Optional[str]:
    text = (locator or "").strip()
    match = IMAGE_PATTERN.match(text)
    return match.group(1).strip() if match else None


def is_image_locator(locator: str) -> bool:
    return parse_image_locator(locator) is not None


def format_locator_label(locator: str) -> str:
    parsed = parse_image_locator(locator)
    if parsed:
        return f"图像模板 · {parsed}"
    return locator or "—"
