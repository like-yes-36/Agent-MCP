# Agent Bridge 本地协作

ChatGPT 桌面端本地对话负责派单。独立的 Python 进程串行领取 SQLite 任务，Codex 在副本中开发，DeepSeek Harness 在另一份副本中审查。工作流在审查通过后把 Codex 的源码变更写回。只运行 Codex 时跳过审查，直接写回。单独审查不会写回。

## Windows 快速开始

准备 Python 3.13、uv、Git、支持本地 MCP 的 ChatGPT 桌面端、Codex CLI 和 DeepSeek Harness。先在两个 CLI 对应的客户端中登录。在 PowerShell 中运行以下命令。

```powershell
git clone https://github.com/like-yes-36/Agent-MCP.git
Set-Location Agent-MCP
uv venv --python 3.13 .venv
uv pip install -r requirements.txt
.\.venv\Scripts\python.exe smoke.py
```

检查输出中两个 CLI 的检测结果。Codex 需要在 PATH 中。DeepSeek 支持默认安装位置及 PATH 中的 dsh。自定义安装时，将 dsh.cmd 的绝对路径单独写入本地文件 `state/dsh.path`，不要加引号。只使用可信的程序路径。

以下命令将备份并追加当前用户已有的 `~/.codex/config.toml`，随后授权本仓库的 demo 目录。请先确认该文件存在并阅读下方数据边界。

```powershell
.\.venv\Scripts\python.exe configure.py
.\start.cmd authorize (Resolve-Path .\demo).Path
(Resolve-Path .\demo).Path
```

在 ChatGPT 本地对话中要求调用 agent_bridge 的 create_project，名称为 demo，路径使用最后一行输出的绝对路径。登记完成后可尝试以下请求。

> 请调用 agent_bridge 的 list_agents，列出已登记项目及 CLI 状态。

> 在 demo 创建任务，检查 add.py 的正负数测试。只运行 run_deepseek，返回任务 ID 和最终状态。

> 在 demo 创建任务，给 add 增加零值测试并运行 unittest。用 start_workflow 交给 Codex 开发和 DeepSeek 审查。用 get_result 查询并汇报结果。

工具未显示时检查桌面设置中的 MCP servers 和当前对话是否在本机运行，必要时新建本地对话。不要在普通云端对话中使用本地路径。

启动任务时自动拉起调度器。也可以双击 [start.cmd](start.cmd)，然后访问 [本机控制台](http://127.0.0.1:18743/)。长任务建议先独立运行启动脚本，避免桌面应用关闭时系统一并终止子进程。网页只读，每 4 秒刷新，显示最近 50 项。聊天不会自动收到推送。

## 作为 ChatGPT 桌面插件使用

在当前仓库根目录执行 `python build_plugin.py` 可生成 `dist/agent-bridge-1.0.0.zip` 和本地插件市场 `dist`。ZIP 包含插件清单、技能、图标和服务器源码，不含虚拟环境、登录信息或任务记录。

已按上方步骤配置本地服务后，运行 `.\install-plugin.ps1` 可备份当前配置，通过 Codex CLI 注册本地市场并安装插件。保留 dist 和原项目目录。重开本地对话，选择 Agent Bridge，先查询可用 Agent。该操作不会上传到插件目录或云端。已有直连配置时同名 MCP 可能由直连配置提供，避免重复派单。

隔离测试可在单独的 PowerShell 窗口执行下列命令，关闭窗口后临时环境变量失效。

```powershell
$env:CODEX_HOME = Join-Path $PWD 'state\plugin-check'
.\install-plugin.ps1
.\.venv\Scripts\python.exe check_plugin.py
```

详见[桌面插件说明](plugins/agent-bridge/README.md)。

## 新项目

1. 在 PowerShell 中明确授权一个独立、可信、无凭据的源代码目录。不要授权用户主目录、整个盘或含生产数据的目录。

```powershell
# 在仓库根目录运行
.\start.cmd authorize "E:\MyProject"
```

2. 在本地对话中要求调用 create_project，名称 myproject，路径填写上面同一个绝对路径。授权和登记均保留在本地数据库。
3. 用 create_task(project, goal) 建草稿。只选择一个操作，传入返回的 task_id。

| 操作 | 行为 |
|---|---|
| run_codex | 编程、测试并写回 |
| run_deepseek | 只读审查 |
| start_workflow | 首次开发和审查，最多再修复三轮 |
| get_task_status / get_result | 查看进度或最终结果 |
| get_messages | 查看需求、开发报告和审查回复 |
| stop_task | 取消草稿或排队项，运行中请求结束进程树 |

每个 CLI 调用限时 15 分钟。中断时保留副本，恢复服务后继续排队任务，已运行任务标记 interrupted，避免重复写入。paused 或 failed 请先检查原因，再新建草稿。停止不撤销已经完成的写入。

## 登录及排查

- list_agents 只检测命令路径。Codex 复用已有登录，用 `codex login status` 检查。后台禁用用户配置以隔离 MCP，使用 Windows workspace-write 沙盒。网络超时时可能等待 HTTPS 回退。
- [review.yml](review.yml) 为本项目的 headless 调用选择 deepseek-account / deepseek-flash。后台模式默认忽略桌面登录，因此通过 --patch 启用 credentials、authorization 和 deepseek-account，由 Harness 自行使用已保存的登录。该文件不含凭据，不会改动全局配置。若出现 ACCOUNT_SIGN_IN_REQUIRED，检查三个条目均为 disabled: false，并确认运行调度器的 Windows 用户已登录 DeepSeek Harness。不要在聊天中发送密钥。
- [bridge.py](bridge.py) 查找本机 CLI，[worker.py](worker.py) 管理队列、超时、快照及写回。调度器未运行时可用 `.\start.cmd debug` 前台查看启动错误。端口 18743 需空闲。
- [configure.py](configure.py) 在追加配置前备份用户 config.toml，重复运行遇到相同配置直接退出。停用时在桌面 MCP 设置中禁用 agent_bridge 即可。

## 数据和权限边界

- 仅处理 worker.py 中 EXT 列出的 UTF-8 源码和 Markdown，最多 500 个文件、5 MB。跳过隐藏目录、常见依赖目录、部分配置和非源码文件，无法依赖完整构建环境。不要用于需要删除、重命名或修改配置的任务。未列入范围的新增文件不会写回。
- 仅在授权范围内写入。检测到源码删除、链接风险、并发修改或审查不通过会停止。多文件写回不保证事务性，建议使用版本控制。只运行可信代码，模型生成的测试也会执行。
- 本机调度不等于离线推理。授权的源码、任务和报告可能发往所选模型服务，消耗现有账号额度。敏感字样过滤不能识别所有秘密。不要输入凭据或提交含秘密的项目。
- state/bridge.db 和 state/jobs/ 分别保留明文任务记录与源码快照，不自动清理。控制台仅监听 127.0.0.1，无用户认证，同机其他用户也可能读取。仅适合可信单用户电脑。

## 验证与重建

```powershell
.\.venv\Scripts\python.exe -m unittest -v test_bridge
.\.venv\Scripts\python.exe -m unittest discover -s demo -v
.\.venv\Scripts\python.exe smoke.py
```

前两项为离线测试。第三项通过 stdio 列举工具。给 smoke.py 增加 run_codex、run_deepseek 或 start_workflow 参数会授权并执行 demo 示例，使用真实账号。

## 许可证

项目采用 [MIT 许可证](LICENSE)。各客户端、模型服务及依赖遵循各自的许可和使用条款。
