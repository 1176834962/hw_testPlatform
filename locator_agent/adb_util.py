"""通过 adb 截取手机画面并生成图像模板定位。"""

from __future__ import annotations

import base64
import re
import subprocess
from typing import Any, Dict, List, Optional, Tuple

from locator_agent.image_locator import build_image_locator
from locator_agent import vision_util


def run_adb(*args: str, serial: str = "") -> subprocess.CompletedProcess:
    cmd = ["adb"]
    if serial:
        cmd.extend(["-s", serial])
    cmd.extend(args)
    return subprocess.run(cmd, capture_output=True, check=False)


def list_devices() -> List[str]:
    result = run_adb("devices")
    devices: List[str] = []
    for line in (result.stdout or b"").decode("utf-8", errors="ignore").splitlines()[1:]:
        line = line.strip()
        if not line or "\t" not in line:
            continue
        serial, state = line.split("\t", 1)
        if state.strip() == "device":
            devices.append(serial.strip())
    return devices


def pick_device(preferred: str = "") -> Optional[str]:
    devices = list_devices()
    if not devices:
        return None
    if preferred and preferred in devices:
        return preferred
    return devices[0]


def device_status(preferred: str = "") -> Dict[str, Any]:
    serial = pick_device(preferred)
    if not serial:
        return {"connected": False, "serial": "", "message": "未检测到 USB 调试设备"}
    state = run_adb("-s", serial, "get-state")
    text = (state.stdout or b"").decode("utf-8", errors="ignore").strip()
    if text != "device":
        return {"connected": False, "serial": serial, "message": f"设备状态异常: {text or state.stderr}"}
    size = get_screen_size(serial)
    return {
        "connected": True,
        "serial": serial,
        "message": "设备就绪",
        "screen_width": size[0],
        "screen_height": size[1],
    }


def get_screen_size(serial: str) -> Tuple[int, int]:
    result = run_adb("-s", serial, "shell", "wm", "size")
    text = (result.stdout or b"").decode("utf-8", errors="ignore")
    match = re.search(r"(\d+)x(\d+)", text)
    if match:
        return int(match.group(1)), int(match.group(2))
    return 1080, 1920


def capture_screenshot(serial: str) -> Tuple[bytes, int, int]:
    result = run_adb("-s", serial, "exec-out", "screencap", "-p")
    if result.returncode != 0 or not result.stdout:
        raise RuntimeError("截屏失败，请确认手机已解锁并在当前页面")
    width, height = get_screen_size(serial)
    return result.stdout, width, height


def _shell_output(result: subprocess.CompletedProcess) -> str:
    return ((result.stdout or b"") + (result.stderr or b"")).decode("utf-8", errors="ignore")


def start_app(serial: str, package: str) -> None:
    """通过 adb monkey 启动/切换 App，不截屏。"""
    result = run_adb(
        "-s",
        serial,
        "shell",
        "monkey",
        "-p",
        package,
        "-c",
        "android.intent.category.LAUNCHER",
        "1",
    )
    out = _shell_output(result)
    if result.returncode == 0 and "Error" not in out:
        return
    if "Events injected" in out:
        return
    raise RuntimeError(out.strip() or f"adb 启动 App 失败: {package}")


def screenshot_base64(serial: str) -> Dict[str, Any]:
    png, width, height = capture_screenshot(serial)
    return {
        "image_base64": base64.b64encode(png).decode("ascii"),
        "width": width,
        "height": height,
    }


def locate_at(
    serial: str,
    x: int,
    y: int,
    *,
    screen_width: int = 0,
    screen_height: int = 0,
    screenshot_png: Optional[bytes] = None,
) -> Dict[str, Any]:
    width, height = screen_width, screen_height
    if width <= 0 or height <= 0:
        width, height = get_screen_size(serial)

    png = screenshot_png
    if png is None:
        png, width, height = capture_screenshot(serial)

    template_image = vision_util.crop_template_from_point(
        png, x, y, screen_width=width, screen_height=height
    )
    return {
        "locator": build_image_locator("element"),
        "locator_type": "image",
        "template_image": template_image,
        "screen_width": width,
        "screen_height": height,
    }
