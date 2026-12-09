@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title Cheat Engine 7.7 Chinese + MCP bootstrap

echo ============================================================
echo   Cheat Engine 7.7 Chinese  ^|  MCP bootstrap + launch
echo ============================================================

rem Cheat Engine cannot load its Lua autorun scripts (the AI bridge) when
rem the install path contains non-ASCII characters. Relocate if needed.
set "MOVETO="
for /f "usebackq delims=" %%D in (`powershell -NoProfile -ExecutionPolicy Bypass -Command "$p='%~dp0'; if($p -match '[^\x20-\x7E]'){ $a=$env:LOCALAPPDATA+'\CheatEngine77-CN'; if($a -match '[^\x20-\x7E]'){ $a=$env:TEMP+'\CheatEngine77-CN' }; if($a -match '[^\x20-\x7E]'){ $a='C:\CE77-CN' }; Write-Output $a }"`) do set "MOVETO=%%D"

if not defined MOVETO goto here
if /i "%MOVETO%\"=="%~dp0" goto here

echo [PATH] Non-ASCII path detected ^(CE cannot load Lua autorun there^):
echo        %~dp0
echo [PATH] Relocating package to: %MOVETO%
robocopy "%~dp0." "%MOVETO%" /E /NFL /NDL /NJH /NJS /NP >nul
if errorlevel 8 (
  echo [X] Copy failed. Extract the zip to a path like D:\CE77-CN and run again.
  pause
  exit /b 1
)
cd /d "%MOVETO%"
echo [PATH] Running from: %CD%

:here
set "CE=%CD%\cheatengine-x86_64.exe"
set "MARK=%CD%\_mcp_setup_done"

if not exist "%CE%" (
  echo [X] cheatengine-x86_64.exe not found in %CD%
  echo     Extract the WHOLE zip first, then run this file from that folder.
  pause
  exit /b 1
)

if exist "%MARK%" goto launch

where python >nul 2>nul
if errorlevel 1 (
  echo [MCP] Python not found - skip AI init ^(CE itself works fine^).
  echo       To enable AI later: install Python 3.9+ and run this file again.
  goto launch
)

echo [MCP] First launch: installing deps + writing Claude config ^(~10s, once^) ...
python "%CD%\setup_mcp.py" --auto
if errorlevel 1 (
  echo [MCP] init failed - CE will still start. See the readme txt for fixes.
) else (
  echo ok> "%MARK%"
  echo [MCP] init done
)

:launch
echo [CE ] launching Cheat Engine ...
start "" "%CE%" --LANG zh_CN
exit /b 0
