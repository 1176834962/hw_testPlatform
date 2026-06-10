"""在 USB 连接的 Android 测试机上执行自动化步骤。"""

from __future__ import annotations

import json
import time
from typing import Any, Dict, List, Optional, Tuple

from locator_agent.adb_util import capture_screenshot, device_status, start_app
from locator_agent.failure_capture import save_failure_screenshot
from locator_agent import device_input
from locator_agent import vision_util

CLOUD_APP_PACKAGE = "com.solavita.cloud"
PARTNER_APP_PACKAGE = "com.solavita.partner"

APP_PACKAGES = {
    "cloud_app": CLOUD_APP_PACKAGE,
    "partner_app": PARTNER_APP_PACKAGE,
}

# 这些步骤不依赖截屏；失败时也不尝试保存失败截图
NO_SCREENSHOT_STEP_TYPES = frozenset({"open_app", "wait"})


def _step_template(step: Dict[str, Any]) -> str:
    return (step.get("locator_template_image") or "").strip()


def _capture_screen(serial: str, retries: int = 3) -> bytes:
    last_exc: Optional[Exception] = None
    for attempt in range(retries):
        if attempt:
            time.sleep(0.5)
        try:
            png, _, _ = capture_screenshot(serial)
            return png
        except Exception as exc:
            last_exc = exc
    raise RuntimeError(str(last_exc or "截屏失败"))


def resolve_step_point(serial: str, step: Dict[str, Any]) -> Tuple[int, int]:
    template = _step_template(step)
    if not template:
        raise RuntimeError("缺少图像模板，请在定位集详情中「从手机截取」并保存")
    last_score = 0.0
    for attempt in range(4):
        if attempt:
            time.sleep(0.5)
        png = _capture_screen(serial, retries=1)
        center, score = vision_util.find_template_center(png, template)
        last_score = score
        if center:
            return center
    raise RuntimeError(
        f"画面上未找到图像模板（OpenCV 相似度 {last_score:.2f}，阈值 {vision_util.DEFAULT_MATCH_THRESHOLD}）"
    )


def tap(serial: str, x: int, y: int) -> None:
    device_input.tap(serial, x, y)


def input_text(serial: str, text: str) -> None:
    device_input.input_text(serial, text)


def swipe(serial: str, x1: int, y1: int, x2: int, y2: int, duration_ms: int = 300) -> None:
    device_input.swipe(serial, x1, y1, x2, y2, duration_ms)


def clear_field(serial: str, x: int, y: int) -> None:
    device_input.clear_field(serial, x, y)


def _swipe_from_center(serial: str, cx: int, cy: int, direction: str) -> None:
    delta = 280
    mapping = {
        "up": (cx, cy + delta, cx, cy - delta),
        "down": (cx, cy - delta, cx, cy + delta),
        "left": (cx + delta, cy, cx - delta, cy),
        "right": (cx - delta, cy, cx + delta, cy),
    }
    if direction not in mapping:
        raise RuntimeError(f"未知滑动方向: {direction}")
    x1, y1, x2, y2 = mapping[direction]
    swipe(serial, x1, y1, x2, y2)


def _assert_template_visible(serial: str, template_b64: str, label: str = "图像") -> None:
    if not template_b64:
        raise RuntimeError(f"缺少{label}模板，请在定位详情中重新「从手机截取」并保存")
    last_score = 0.0
    for attempt in range(4):
        if attempt:
            time.sleep(0.6)
        png = _capture_screen(serial, retries=1)
        found, score = vision_util.screen_contains_template(png, template_b64)
        last_score = score
        if found:
            return
    raise RuntimeError(f"画面上未匹配到{label}（OpenCV 相似度 {last_score:.2f}，阈值 {vision_util.DEFAULT_MATCH_THRESHOLD}）")


def _execute_assert(serial: str, step: Dict[str, Any]) -> None:
    template = _step_template(step)
    _assert_template_visible(serial, template, "定位")


def execute_one_step(serial: str, step: Dict[str, Any]) -> None:
    step_type = step.get("step_type") or ""
    params = step.get("params_json") or "{}"
    if isinstance(params, str):
        try:
            params = json.loads(params or "{}")
        except json.JSONDecodeError:
            params = {}

    if step_type == "open_app":
        app_key = params.get("app_key") or ""
        package = APP_PACKAGES.get(app_key)
        if not package:
            raise RuntimeError(f"未知 App: {app_key}")
        start_app(serial, package)
        time.sleep(2)
        return

    if step_type == "wait":
        seconds = float(params.get("seconds") or 0)
        if seconds <= 0:
            raise RuntimeError("等待秒数无效")
        time.sleep(seconds)
        return

    if step_type == "assert":
        _execute_assert(serial, step)
        return

    if step_type == "use_locator":
        action = (step.get("action") or "click").strip()
        cx, cy = resolve_step_point(serial, step)
        if action == "click":
            tap(serial, cx, cy)
            time.sleep(0.5)
            return
        if action == "long_press":
            device_input.long_press(serial, cx, cy)
            time.sleep(0.5)
            return
        if action == "input":
            tap(serial, cx, cy)
            time.sleep(0.3)
            input_text(serial, str(params.get("text") or ""))
            time.sleep(0.3)
            return
        if action == "clear":
            clear_field(serial, cx, cy)
            time.sleep(0.3)
            return
        if action == "swipe":
            _swipe_from_center(serial, cx, cy, str(params.get("direction") or "up"))
            time.sleep(0.5)
            return
        raise RuntimeError(f"不支持的操作: {action}")

    raise RuntimeError(f"不支持的步骤类型: {step_type}")


def execute_run(
    steps: List[Dict[str, Any]],
    step_logs: List[Dict[str, Any]],
    preferred_serial: str = "",
    run_id: int = 0,
) -> Dict[str, Any]:
    status = device_status(preferred_serial)
    if not status.get("connected"):
        raise RuntimeError(status.get("message") or "未检测到 USB 设备")
    serial = status["serial"]

    logs = [dict(log) for log in step_logs]
    # 快照数组顺序即 UI 顺序；仅当 sort_order 互不重复时才重排（避免全为 0 时按 id 乱序）
    orders = [s.get("sort_order", 0) for s in steps]
    if len(steps) > 1 and len(set(orders)) == len(orders):
        ordered_steps = sorted(steps, key=lambda s: s.get("sort_order", 0))
    else:
        ordered_steps = list(steps)
    log_by_step_id = {log.get("step_id"): log for log in logs if log.get("step_id") is not None}

    for index, step in enumerate(ordered_steps):
        log = log_by_step_id.get(step.get("id"))
        if log is None and index < len(logs):
            log = logs[index]
        if log is None:
            log = {
                "step_id": step.get("id"),
                "sort_order": step.get("sort_order", index),
                "step_type": step.get("step_type", ""),
                "summary": "",
                "status": "pending",
                "message": "",
            }
            logs.append(log)
        log["status"] = "running"
        log["message"] = "执行中…"
        try:
            execute_one_step(serial, step)
            log["status"] = "completed"
            step_type = step.get("step_type") or ""
            if step_type == "assert":
                log["message"] = "断言通过"
            elif step_type == "open_app":
                log["message"] = "已通过 adb monkey 启动 App"
            else:
                log["message"] = "成功"
        except Exception as exc:
            log["status"] = "failed"
            log["message"] = str(exc)
            failure_meta: Dict[str, Any] = {}
            if (step.get("step_type") or "") not in NO_SCREENSHOT_STEP_TYPES:
                try:
                    png = _capture_screen(serial, retries=1)
                    failure_meta = save_failure_screenshot(
                        png, step_index=index + 1, run_id=run_id
                    )
                    log["message"] = (
                        f"{exc}（失败截图已保存：{failure_meta.get('failure_screenshot_filename', '')}）"
                    )
                except Exception as shot_exc:
                    log["message"] = f"{exc}（失败截图保存失败：{shot_exc}）"
            for rest in logs[index + 1 :]:
                rest["status"] = "skipped"
                rest["message"] = "前序步骤失败，已跳过"
            step_label = (log.get("summary") or "").strip() or (step.get("step_type") or "")
            step_hint = f"（{step_label}）" if step_label else ""
            result: Dict[str, Any] = {
                "status": "failed",
                "result_message": f"第 {index + 1} 步失败{step_hint}：{exc}",
                "step_logs": logs,
                "device_serial": serial,
                "failure_step_index": index + 1,
            }
            result.update(failure_meta)
            return result

    return {
        "status": "completed",
        "result_message": f"全部 {len(ordered_steps)} 步执行完成（设备 {serial}）",
        "step_logs": logs,
        "device_serial": serial,
    }
