#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cheat Engine MCP 配置（Windows）

默认交互运行；加 --auto 用于「启动-CE-中文-含MCP.bat」首次启动时静默跑一遍。

做三件事：
1) 检查 Python 版本，安装 MCP 服务端依赖（mcp<2 + pywin32）
2) 检查 CE 的 autorun 桥接与 MCP 服务端是否就位
3) 把 MCP 服务写进 Claude Desktop 配置（存在则合并，不覆盖其它 server）
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))          # 包根目录
MCP_DIR = os.path.join(HERE, "MCP", "MCP_Server")          # MCP 服务端
AUTORUN = os.path.join(HERE, "autorun", "zz_mcp_bridge.lua")
SERVER = os.path.join(MCP_DIR, "mcp_cheatengine.py")
BRIDGE = os.path.join(MCP_DIR, "ce_mcp_bridge.lua")
REQ = os.path.join(MCP_DIR, "requirements.txt")
AUTO = "--auto" in sys.argv


def log(msg=""):
    print(msg, flush=True)


def fail(msg, hint=""):
    log(msg)
    if hint:
        log(hint)
    sys.exit(1)


def check_python():
    if sys.version_info < (3, 9):
        fail("[X] 需要 Python 3.9+，当前 %s" % sys.version.split()[0],
             "    去 https://www.python.org/downloads/windows/ 安装，勾选 Add to PATH")
    log("[1/3] Python %s  OK" % sys.version.split()[0])


def deps_ready():
    try:
        import mcp  # noqa: F401
        import win32file  # noqa: F401
        return True
    except Exception:
        return False


def install_deps():
    if deps_ready():
        log("      依赖已就位（mcp + pywin32）")
        return
    if not os.path.isfile(REQ):
        fail("[X] 找不到 %s" % REQ, "    请确认压缩包完整解压（MCP 文件夹要和 exe 在一起）")
    log("      安装依赖（清华镜像，首次约 10-30 秒）...")
    cmd = [sys.executable, "-m", "pip", "install", "-r", REQ,
           "-i", "https://pypi.tuna.tsinghua.edu.cn/simple"]
    if AUTO:
        cmd += ["-q", "--disable-pip-version-check"]
    else:
        cmd += ["--progress-bar", "off"]
    r = subprocess.run(cmd)
    if r.returncode != 0:
        log("[!] 依赖安装返回 %d，可重试或换官方源" % r.returncode)
    if not deps_ready():
        fail("[!] 依赖自检失败",
             '    手动执行："%s" -m pip install "mcp<2" pywin32' % sys.executable)
    log("      依赖安装完成，自检通过")


def check_files():
    ok = True
    for p, name in ((AUTORUN, "autorun\\zz_mcp_bridge.lua"),
                    (BRIDGE, "MCP\\MCP_Server\\ce_mcp_bridge.lua"),
                    (SERVER, "MCP\\MCP_Server\\mcp_cheatengine.py")):
        if os.path.isfile(p):
            log("      %s  OK" % name)
        else:
            log("[X] 缺少 %s" % name)
            ok = False
    if not ok:
        sys.exit(1)


def claude_config_path():
    appdata = os.environ.get("APPDATA") or os.path.expanduser("~")
    return os.path.join(appdata, "Claude", "claude_desktop_config.json")


def write_claude_config():
    cfg_path = claude_config_path()
    os.makedirs(os.path.dirname(cfg_path), exist_ok=True)
    data = {}
    if os.path.isfile(cfg_path):
        try:
            with open(cfg_path, "r", encoding="utf-8") as f:
                data = json.load(f) or {}
        except Exception:
            bak = cfg_path + ".bak"
            os.replace(cfg_path, bak)
            log("      [!] 原配置不是合法 JSON，已备份为 %s" % bak)
            data = {}
    servers = data.setdefault("mcpServers", {})
    servers["cheatengine"] = {
        "command": sys.executable,
        "args": [SERVER],
        "cwd": MCP_DIR,
        "env": {"PYTHONIOENCODING": "utf-8"},
    }
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    log("      已写入 %s" % cfg_path)


def main():
    log("=" * 64)
    log("Cheat Engine 7.7 MCP 配置")
    log("包目录：%s" % HERE)
    log("=" * 64)
    check_python()
    install_deps()
    log("[2/3] 检查桥接文件")
    check_files()
    log("[3/3] 写入 Claude Desktop 配置")
    write_claude_config()
    if not AUTO:
        log()
        log("完成。下一步：")
        log("  1. 双击 启动-CE-中文-含MCP.bat（或直接开 cheatengine-x86_64.exe）")
        log("  2. 完全退出并重启 Claude Desktop（托盘退出）")
        log("  3. 在 Claude 里问：用 cheatengine 列出当前进程")
        log("CE 必须保持运行；关掉 CE = 工具失效，重开即可。")


if __name__ == "__main__":
    main()
