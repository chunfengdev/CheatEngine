# Cheat Engine 7.7 · 汉化 64 位 · 自用版（含 MCP / AI 桥接）

基于官方 **Cheat Engine 7.7（EZ 签名版）** 的便携版，做完两件事：

1. **完整汉化** —— `languages/zh_CN/`，4875 行中已译 4803 行；
2. **接上 AI** —— 通过命名管道把 CE 的 **175 个能力**暴露成 MCP 工具，让 DSH / Claude Desktop 直接用自然语言操作内存扫描、反汇编、断点、结构体分析。

> 只做汉化 + MCP 桥接，CE 本体功能与官方 7.7 一致。无病毒、无捆绑。

---

## 直接下载

不想 clone 的，下载仓库根目录的 **[`CheatEngine-7.7-CHS-MCP.zip`](CheatEngine-7.7-CHS-MCP.zip)**（38.9 MB，381 个文件，解压即用）。解压后目录名不要带中文。

---

## 快速开始

```
git clone https://github.com/chunfengdev/CheatEngine.git E:\CE77-CN
cd E:\CE77-CN
```

双击 **`启动-CE-中文-含MCP.bat`**。它会自动：

1. 检查 Python 与 `mcp` / `pywin32` 依赖；
2. 校验桥接脚本 `autorun/zz_mcp_bridge.lua`、`MCP/MCP_Server/ce_mcp_bridge.lua`；
3. 写入 / 更新 Claude Desktop 配置；
4. 以 `--LANG zh_CN` 启动 `cheatengine-x86_64.exe`。

首次运行后生成 `_mcp_setup_done` 标记，后续启动跳过依赖检查（想重跑就删掉该文件）。

---

## 三条硬性注意

| 注意 | 原因 |
| --- | --- |
| **必须放纯英文路径** | CE 的 `autorun/` 不加载非 ASCII 路径下的脚本，桥接会失效 |
| **只开一个 CE 实例** | 同目录再开第二个，新实例几秒内自杀，两个约 12 秒后一起退出 |
| **桥接单客户端** | 命名管道单实例：DSH 连着时 Claude Desktop 连不上，反之亦然 |

---

## 接入 AI

### 通道 A：DSH

```
plugin_manager install_bundle  target=<仓库路径>\MCP\dsh-bundle-cheatengine
```

工具名形如 `mcp__cheatengine__read_memory`。然后直接说人话：

- 「列出所有进程，找到 notepad.exe 的 PID」
- 「附加到 notepad.exe，扫 4 字节数值 100，把地址列出来」
- 「读 0x7FF6... 处的 32 字节，反汇编给我看」
- 「搜 AOB 模式 `48 89 5C 24`，限制在模块主体里」
- 「下硬件写入断点，找出谁在改这个地址」

> `MCP/dsh-bundle-cheatengine/cordis.patch.yml` 里写死了 python 与脚本绝对路径，挪目录后要同步改。

### 通道 B：Claude Desktop

`%APPDATA%\Claude\claude_desktop_config.json` 中加入 `cheatengine` 服务项，重启客户端即可。

---

## 自检

双击 **`自用-验证MCP.bat`**：

```
pipe=OK
server=cheatengine tools=175 call_ok=True        ← 完整握手通过
```

```
pipe=BUSY
OK: bridge is alive but already occupied by another MCP client
```

异常对照：

- `pipe=MISSING` → CE 没启动，或目录被放进了中文路径。
- `HANDSHAKE_FAIL` / `tools=` 很小 / import 报错 → `python -m pip install -r MCP/MCP_Server/requirements.txt`
  （**必须 `mcp<2`**，装成 2.x 会报 `No module named 'mcp.server.fastmcp'`）。

---

## 目录说明

| 路径 | 说明 |
| --- | --- |
| `cheatengine-x86_64.exe` | 64 位主程序（官方签名 CE 7.7） |
| `cheatengine-i386.exe` | 32 位主程序 |
| `启动-CE-中文-含MCP.bat` | 唯一入口：初始化 + 中文启动 |
| `languages/zh_CN/` | 汉化语言包 |
| `autorun/zz_mcp_bridge.lua` | MCP 桥接自动加载（相对包根路径） |
| `MCP/MCP_Server/` | 桥接端 `ce_mcp_bridge.lua` + 服务端 `mcp_cheatengine.py` |
| `MCP/dsh-bundle-cheatengine/` | DSH bundle（`package.json` + `cordis.patch.yml`） |
| `setup_mcp.py` | 依赖安装 / 配置写入，`--auto` 静默模式 |
| `自用-验证MCP.bat` | 一键自检：管道 + 握手 + 工具数 |
| `自用说明.md` | 完整使用说明 |
| `使用说明-必读.txt` | 给朋友用的通用说明（含中文目录自动迁移） |

---

## 已知边界

- ini 里「上次附加进程」不会自动删除，标题栏显示灰色进程名属正常。
- 内核调试（DBK / DBVM）需手动安装驱动，杀软实时防护可能拦截。
- 语言包仍有 72 行未译。

## 卸载

1. `plugin_manager remove_bundle  target=@local/cheatengine-mcp`
2. 删除本目录
3. 手动清掉 `claude_desktop_config.json` 里的 `cheatengine` 键
