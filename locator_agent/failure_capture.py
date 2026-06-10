"""步骤失败时保存手机截屏。"""

from __future__ import annotations

import base64
from datetime import datetime
from pathlib import Path

FAILURE_DIR = Path(__file__).resolve().parent / "failure_screenshots"


def save_failure_screenshot(
    png_bytes: bytes,
    *,
    step_index: int,
    run_id: int = 0,
) -> dict:
    """写入本地 PNG，并返回 base64 供前端上传到平台。"""
    FAILURE_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    prefix = f"run{run_id}_" if run_id else ""
    filename = f"{prefix}step{step_index}_{stamp}.png"
    path = FAILURE_DIR / filename
    path.write_bytes(png_bytes)
    return {
        "failure_screenshot_path": str(path),
        "failure_screenshot_filename": filename,
        "failure_screenshot_base64": base64.b64encode(png_bytes).decode("ascii"),
        "failure_step_index": step_index,
    }
