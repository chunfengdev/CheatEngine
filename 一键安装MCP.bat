@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================================
echo   Cheat Engine MCP 一键配置
echo ============================================================
where python >nul 2>nul
if errorlevel 1 (
  echo [X] 没找到 python 命令。
  echo     请先安装 Python 3.9+：https://www.python.org/downloads/windows/
  echo     安装时务必勾选 "Add python.exe to PATH"，装完重开这个窗口。
  pause
  exit /b 1
)
python "%~dp0setup_mcp.py"
echo.
pause
