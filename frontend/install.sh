#!/bin/bash
set -e
cd "$(dirname "$0")"

echo "清理..."
rm -rf node_modules package-lock.json yarn.lock .npm-cache

echo "清理 npm 全局缓存（修复 zlib/checksum 错误）..."
npm cache clean --force 2>/dev/null || true

echo "安装依赖..."
npm install --prefer-online --no-fund --no-audit

echo "完成。运行: npm run dev"
