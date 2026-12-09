import asyncio
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(HERE, "mcp_cheatengine.py")
PIPE = r"\\.\pipe\CE_MCP_Bridge_v99"


def pipe_state():
    """Return OK / BUSY / MISSING / FAIL(reason)."""
    try:
        import win32file
    except Exception as exc:
        return "FAIL(no pywin32: %s)" % exc
    try:
        h = win32file.CreateFile(
            PIPE, win32file.GENERIC_READ | win32file.GENERIC_WRITE,
            0, None, win32file.OPEN_EXISTING, 0, None,
        )
        win32file.CloseHandle(h)
        return "OK"
    except Exception as exc:
        code = getattr(exc, "winerror", None) or (exc.args[0] if exc.args else None)
        if code == 231:      # ERROR_PIPE_BUSY - bridge alive, another client holds it
            return "BUSY"
        if code == 2:        # ERROR_FILE_NOT_FOUND - bridge not created
            return "MISSING"
        return "FAIL(code=%s %s)" % (code, exc)


async def handshake():
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    params = StdioServerParameters(
        command=sys.executable, args=[SERVER], cwd=HERE,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await asyncio.wait_for(s.initialize(), 30)
            tools = await asyncio.wait_for(s.list_tools(), 60)
            call = await asyncio.wait_for(s.call_tool("get_process_list", {}), 60)
            text = "".join(getattr(c, "text", "") for c in call.content)
            return len(tools.tools), '"success": true' in text


async def main():
    state = pipe_state()
    print("pipe=%s" % state)
    if state == "MISSING":
        print("HINT: Cheat Engine is not running, or the folder is on a non-ASCII path")
        print("      (CE does not load autorun\\*.lua from paths with Chinese characters).")
        return 1
    if state.startswith("FAIL"):
        print("HINT: pywin32 missing? python -m pip install pywin32")
        return 1
    if state == "BUSY":
        print("OK: bridge is alive but already occupied by another MCP client")
        print("    (DSH or Claude Desktop). Close it to run a full handshake here.")
        return 0
    try:
        n, ok = await handshake()
    except Exception as exc:
        print("HANDSHAKE_FAIL(%s)" % exc)
        return 1
    print("server=cheatengine tools=%d call_ok=%s" % (n, ok))
    return 0 if ok and n > 50 else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
