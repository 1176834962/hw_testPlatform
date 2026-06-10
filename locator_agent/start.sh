#!/usr/bin/env bash
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if ! python3 -c "import uiautomator2" 2>/dev/null; then
  echo "[locator-agent] 提示: 未安装 uiautomator2，部分机型无法模拟点击。"
  echo "  请执行: pip3 install -r locator_agent/requirements.txt"
fi
exec python3 -m locator_agent.server
