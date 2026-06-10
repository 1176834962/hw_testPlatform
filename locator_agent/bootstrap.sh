#!/usr/bin/env bash
# 从平台服务器下载 locator_agent 并在本机启动（需 USB + adb + python3）
set -euo pipefail

API_BASE="${LOCATOR_API_BASE:-${1:-}}"
if [[ -z "$API_BASE" ]]; then
  echo "用法: LOCATOR_API_BASE=https://你的域名/api bash bootstrap.sh"
  echo "  或: bash bootstrap.sh https://你的域名/api"
  exit 1
fi
API_BASE="${API_BASE%/}"

INSTALL_DIR="${LOCATOR_AGENT_HOME:-$HOME/.test-platform/locator-agent}"
PKG_URL="$API_BASE/automation/locator-agent/package.zip"
TMP_ZIP="$(mktemp -t locator-agent.XXXXXX.zip)"

cleanup() { rm -f "$TMP_ZIP"; }
trap cleanup EXIT

echo "[locator-agent] 安装目录: $INSTALL_DIR"
mkdir -p "$INSTALL_DIR"

echo "[locator-agent] 从服务器下载组件..."
curl -fsSL "$PKG_URL" -o "$TMP_ZIP"
unzip -qo "$TMP_ZIP" -d "$INSTALL_DIR"

echo "[locator-agent] 安装 Python 依赖..."
if ! python3 -c "import uiautomator2" 2>/dev/null; then
  pip3 install -r "$INSTALL_DIR/locator_agent/requirements.txt" -q --user \
    || pip3 install -r "$INSTALL_DIR/locator_agent/requirements.txt" -q
fi

if ! command -v adb >/dev/null 2>&1; then
  echo "[警告] 未找到 adb，请安装 Android Platform Tools 后再连接手机"
else
  echo "[locator-agent] 已连接设备:"
  adb devices || true
fi

echo ""
echo "[locator-agent] 启动本机助手 http://127.0.0.1:8765"
echo "  · 请 USB 连接手机并保持本窗口打开"
echo "  · 回到浏览器自动化页面，状态应变为「本机助手已就绪」"
echo "  · 关闭本窗口即停止助手"
echo ""

cd "$INSTALL_DIR"
exec bash locator_agent/start.sh
