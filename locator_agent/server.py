"""本机定位助手：读取 USB 手机截屏并解析点击坐标。"""

from __future__ import annotations

import base64
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict
from urllib.parse import urlparse

from locator_agent.adb_util import device_status, locate_at, screenshot_base64
from locator_agent.executor import execute_run

HOST = os.getenv("LOCATOR_AGENT_HOST", "127.0.0.1")
PORT = int(os.getenv("LOCATOR_AGENT_PORT", "8765"))
ADB_SERIAL = os.getenv("ADB_DEVICE_SERIAL", "")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return

    def _send_json(self, status: int, payload: Dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/status":
            self._send_json(200, device_status(ADB_SERIAL))
            return
        if path == "/api/screenshot":
            status = device_status(ADB_SERIAL)
            if not status.get("connected"):
                self._send_json(400, {"detail": status.get("message", "设备未连接")})
                return
            try:
                data = screenshot_base64(status["serial"])
                data["serial"] = status["serial"]
                self._send_json(200, data)
            except Exception as exc:
                self._send_json(400, {"detail": str(exc)})
            return
        self._send_json(404, {"detail": "Not Found"})

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/execute":
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length).decode("utf-8") if length else "{}"
            try:
                payload = json.loads(raw or "{}")
                steps = payload.get("steps") or []
                step_logs = payload.get("step_logs") or []
                run_id = int(payload.get("run_id") or 0)
                if not steps:
                    self._send_json(400, {"detail": "缺少步骤数据"})
                    return
                result = execute_run(steps, step_logs, ADB_SERIAL, run_id=run_id)
                self._send_json(200, result)
            except Exception as exc:
                self._send_json(400, {"detail": str(exc)})
            return
        if path != "/api/locate":
            self._send_json(404, {"detail": "Not Found"})
            return
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        try:
            payload = json.loads(raw or "{}")
            x = int(payload.get("x", 0))
            y = int(payload.get("y", 0))
            width = int(payload.get("width", 0) or 0)
            height = int(payload.get("height", 0) or 0)
            image_b64 = (payload.get("image_base64") or "").strip()
            screenshot_png = None
            if image_b64:
                if image_b64.startswith("data:"):
                    image_b64 = image_b64.split(",", 1)[-1]
                screenshot_png = base64.b64decode(image_b64)
        except (TypeError, ValueError):
            self._send_json(400, {"detail": "坐标无效"})
            return
        status = device_status(ADB_SERIAL)
        if not status.get("connected"):
            self._send_json(400, {"detail": status.get("message", "设备未连接")})
            return
        try:
            result = locate_at(
                status["serial"],
                x,
                y,
                screen_width=width or int(status.get("screen_width") or 0),
                screen_height=height or int(status.get("screen_height") or 0),
                screenshot_png=screenshot_png,
            )
            self._send_json(200, result)
        except Exception as exc:
            self._send_json(400, {"detail": str(exc)})


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"[locator-agent] http://{HOST}:{PORT}  （需 USB 连接手机并开启调试）")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[locator-agent] 已退出")


if __name__ == "__main__":
    main()
