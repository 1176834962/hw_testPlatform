"""截屏视觉识别：OpenCV 灰度模板匹配。"""

from __future__ import annotations

import base64
import io
from typing import Optional, Tuple

import cv2
import numpy as np
from PIL import Image

DEFAULT_MATCH_THRESHOLD = 0.72
MATCH_SCALES = (0.75, 0.85, 0.95, 1.0, 1.05, 1.15, 1.25)


def _to_grayscale(img: np.ndarray) -> np.ndarray:
    if img.ndim == 2:
        return img
    if img.shape[2] == 1:
        return img[:, :, 0]
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


def _decode_image_bytes(data: bytes) -> np.ndarray:
    arr = np.frombuffer(data, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise RuntimeError("无法解码图像")
    return img


def _decode_base64_image(b64: str) -> np.ndarray:
    raw = (b64 or "").strip()
    if raw.startswith("data:"):
        raw = raw.split(",", 1)[-1]
    return _decode_image_bytes(base64.b64decode(raw))


def _match_best_scale(
    screen: np.ndarray,
    template: np.ndarray,
) -> Tuple[float, Optional[Tuple[int, int]]]:
    screen = _to_grayscale(screen)
    template = _to_grayscale(template)
    th0, tw0 = template.shape[:2]
    sh, sw = screen.shape[:2]
    best_score = 0.0
    best_center: Optional[Tuple[int, int]] = None

    for scale in MATCH_SCALES:
        tw = max(8, int(tw0 * scale))
        th = max(8, int(th0 * scale))
        if th > sh or tw > sw:
            continue
        if scale == 1.0:
            scaled = template
        else:
            interp = cv2.INTER_AREA if scale < 1.0 else cv2.INTER_LINEAR
            scaled = cv2.resize(template, (tw, th), interpolation=interp)
        result = cv2.matchTemplate(screen, scaled, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)
        score = float(max_val)
        if score > best_score:
            best_score = score
            best_center = (max_loc[0] + tw // 2, max_loc[1] + th // 2)

    return best_score, best_center


def crop_template_from_point(
    png_bytes: bytes,
    x: int,
    y: int,
    *,
    screen_width: int = 0,
    screen_height: int = 0,
    ratio: float = 0.14,
) -> str:
    img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    w, h = img.size
    if screen_width > 0 and screen_height > 0 and (w, h) != (screen_width, screen_height):
        x = int(x * w / screen_width)
        y = int(y * h / screen_height)

    short = min(w, h)
    size = max(48, min(int(short * ratio), 240))
    half = size // 2
    left = max(0, x - half)
    top = max(0, y - half)
    right = min(w, left + size)
    bottom = min(h, top + size)
    crop = img.crop((left, top, right, bottom))
    gray = np.array(crop.convert("L"), dtype=np.uint8)
    buf = io.BytesIO()
    Image.fromarray(gray, mode="L").save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def match_template(
    screen_png: bytes,
    template_b64: str,
    threshold: float = DEFAULT_MATCH_THRESHOLD,
) -> Tuple[bool, float]:
    screen = _decode_image_bytes(screen_png)
    template = _decode_base64_image(template_b64)
    score, _ = _match_best_scale(screen, template)
    return score >= threshold, score


def find_template_center(
    screen_png: bytes,
    template_b64: str,
    threshold: float = DEFAULT_MATCH_THRESHOLD,
) -> Tuple[Optional[Tuple[int, int]], float]:
    screen = _decode_image_bytes(screen_png)
    template = _decode_base64_image(template_b64)
    score, center = _match_best_scale(screen, template)
    if score >= threshold and center is not None:
        return center, score
    return None, score


def screen_contains_template(
    screen_png: bytes,
    template_b64: str,
    threshold: float = DEFAULT_MATCH_THRESHOLD,
) -> Tuple[bool, float]:
    try:
        return match_template(screen_png, template_b64, threshold)
    except Exception:
        return False, 0.0
