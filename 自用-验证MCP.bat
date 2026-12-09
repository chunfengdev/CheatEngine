@echo off
chcp 65001 >nul
title Cheat Engine MCP self check
cd /d "%~dp0"
echo [self check] dir = %CD%
echo.
where python >nul 2>&1
if errorlevel 1 (
  echo [FAIL] python not found in PATH
  pause
  exit /b 1
)
python "%CD%\MCP\MCP_Server\_selfcheck.py"
set RC=%ERRORLEVEL%
echo.
if "%RC%"=="0" (echo [OK] MCP bridge reachable) else (echo [FAIL] exit=%RC%  -- see messages above)
pause
exit /b %RC%