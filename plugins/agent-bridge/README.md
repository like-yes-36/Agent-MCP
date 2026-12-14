# Agent Bridge 桌面插件

支持 Windows 本地对话。需要 Python 3.13（python 在 PATH 中）、Codex CLI 和 DeepSeek Harness。先登录所需的客户端。

已有 Agent Bridge 的用户可直接复用原项目目录、虚拟环境、授权列表和任务记录。启动器依次检查 AGENT_BRIDGE_HOME、用户 .codex/config.toml 中 agent_bridge 的 bridge.py 路径及用户目录下的 Agent-MCP。不要将路径指向不可信目录。

独立 ZIP 用户可以将随附的 server 文件夹复制到一个新的、长期保留的目录，例如用户目录下的 Agent-MCP。在该目录中运行以下命令。不要覆盖已有的项目或将虚拟环境放入插件缓存。

```powershell
uv venv --python 3.13 .venv
uv pip install -r requirements.txt
.\start.cmd authorize (Resolve-Path .\demo).Path
```

如使用其他目录，在启动桌面应用前将 AGENT_BRIDGE_HOME 设为该绝对路径。非默认 DeepSeek 安装可将 dsh.cmd 的完整路径写入该目录下的 state/dsh.path。

从源码安装时，在仓库根目录运行 python build_plugin.py，再运行 codex plugin marketplace add ./dist 和 codex plugin add agent-bridge@agent-bridge-local。保留 dist 目录。安装后重新打开本地对话，选择 Agent Bridge，先查询可用 Agent。已有直连 MCP 时避免同时发起两次任务。

本插件调用本机进程。模型服务可能接收任务与源码并消耗额度。仅授权可信、无敏感数据的项目。开发模式会写回代码，审查模式只处理副本。任务和副本以明文保留在 state，控制台在 127.0.0.1:18743，仅适用于可信单用户设备。
