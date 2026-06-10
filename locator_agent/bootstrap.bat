@echo off
setlocal EnableExtensions
if "%~1"=="" (
  echo 用法: bootstrap.bat https://你的域名/api
  exit /b 1
)
set "API_BASE=%~1"
if "%API_BASE:~-1%"=="/" set "API_BASE=%API_BASE:~0,-1%"

set "INSTALL_DIR=%USERPROFILE%\.test-platform\locator-agent"
set "PKG_URL=%API_BASE%/automation/locator-agent/package.zip"
set "TMP_ZIP=%TEMP%\locator-agent.zip"

if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

echo [locator-agent] 下载组件...
curl -fsSL "%PKG_URL%" -o "%TMP_ZIP%"
if errorlevel 1 (
  echo 下载失败，请检查网络与 API 地址
  pause
  exit /b 1
)

echo [locator-agent] 解压到 %INSTALL_DIR% ...
powershell -NoProfile -Command "Expand-Archive -Path '%TMP_ZIP%' -DestinationPath '%INSTALL_DIR%' -Force"
del "%TMP_ZIP%" 2>nul

echo [locator-agent] 安装 Python 依赖...
python -m pip install -r "%INSTALL_DIR%\locator_agent\requirements.txt" -q

where adb >nul 2>nul
if errorlevel 1 (
  echo [警告] 未找到 adb，请安装 Android Platform Tools
) else (
  adb devices
)

echo.
echo [locator-agent] 启动 http://127.0.0.1:8765
echo   保持本窗口打开，回到浏览器使用自动化功能
echo.
cd /d "%INSTALL_DIR%"
python -m locator_agent.server
pause
