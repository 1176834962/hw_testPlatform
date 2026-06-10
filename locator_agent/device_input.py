"""设备触控：adb input 失败时改用 uiautomator2（atx-agent），绕过 INJECT_EVENTS 限制。"""

from __future__ import annotations

import re
from typing import Dict

from locator_agent.adb_util import run_adb

_u2_cache: Dict[str, object] = {}

PERMISSION_HINT = (
    "若仍失败，请在手机「开发者选项」中开启 USB 调试(安全设置)/允许模拟点击，"
    "并确保目标 App 在前台。"
)


def _adb_output(result) -> str:
    return ((result.stdout or b"") + (result.stderr or b"")).decode("utf-8", errors="ignore")


def _needs_u2_fallback(text: str) -> bool:
    t = text or ""
    return (
        "INJECT_EVENTS" in t
        or "SecurityException" in t
        or "Injecting to another application" in t
    )


def _get_u2(serial: str):
    if serial in _u2_cache:
        return _u2_cache[serial]
    try:
        import uiautomator2 as u2
    except ImportError as exc:
        raise RuntimeError(
            "adb 无法模拟点击（INJECT_EVENTS）。请先安装 uiautomator2：\n"
            "  pip3 install uiautomator2\n"
            "安装后重启 ./locator_agent/start.sh（首次会在手机安装 atx-agent）。\n"
            + PERMISSION_HINT
        ) from exc
    device = u2.connect(serial)
    _u2_cache[serial] = device
    return device


def tap(serial: str, x: int, y: int) -> None:
    result = run_adb("-s", serial, "shell", "input", "tap", str(x), str(y))
    out = _adb_output(result)
    if result.returncode == 0 and not _needs_u2_fallback(out):
        return
    if not _needs_u2_fallback(out):
        raise RuntimeError(out.strip() or "点击失败")
    d = _get_u2(serial)
    d.click(x, y)


def swipe(serial: str, x1: int, y1: int, x2: int, y2: int, duration_ms: int = 300) -> None:
    result = run_adb(
        "-s",
        serial,
        "shell",
        "input",
        "swipe",
        str(x1),
        str(y1),
        str(x2),
        str(y2),
        str(duration_ms),
    )
    out = _adb_output(result)
    if result.returncode == 0 and not _needs_u2_fallback(out):
        return
    if result.returncode != 0 and not _needs_u2_fallback(out):
        raise RuntimeError(out.strip() or "滑动失败")
    seconds = max(duration_ms / 1000.0, 0.05)
    d = _get_u2(serial)
    d.swipe(x1, y1, x2, y2, seconds)


def long_press(serial: str, x: int, y: int, duration_ms: int = 800) -> None:
    result = run_adb(
        "-s",
        serial,
        "shell",
        "input",
        "swipe",
        str(x),
        str(y),
        str(x),
        str(y),
        str(duration_ms),
    )
    out = _adb_output(result)
    if result.returncode == 0 and not _needs_u2_fallback(out):
        return
    if result.returncode != 0 and not _needs_u2_fallback(out):
        raise RuntimeError(out.strip() or "长按失败")
    d = _get_u2(serial)
    d.long_click(x, y, duration=duration_ms / 1000.0)


def input_text(serial: str, text: str) -> None:
    if not text:
        return
    # 优先 u2，兼容 @ 和常见字符；adb input text 在部分机型也会报 INJECT_EVENTS
    try:
        d = _get_u2(serial)
        try:
            d.set_fastinput_ime(True)
        except Exception:
            pass
        d.send_keys(text)
        return
    except RuntimeError:
        raise
    except Exception as exc:
        if re.search(r"[^\x00-\x7F]", text):
            raise RuntimeError(f"输入失败：{exc}。{PERMISSION_HINT}") from exc


def clear_field(serial: str, x: int, y: int) -> None:
    tap(serial, x, y)
    try:
        d = _get_u2(serial)
        d.clear_text()
        return
    except Exception:
        pass
    for _ in range(30):
        run_adb("-s", serial, "shell", "input", "keyevent", "67")
