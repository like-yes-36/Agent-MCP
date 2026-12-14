"""Add only the local MCP entry. Refuse to overwrite a different configuration."""
import datetime,json,shutil,sys,tomllib
from pathlib import Path
root = Path(__file__).resolve().parent
target = Path.home()/".codex"/"config.toml"
raw = target.read_bytes()
before = tomllib.loads(raw.decode("utf-8-sig"))
server = dict(command=str(root/".venv"/"Scripts"/"python.exe"),args=[str(root/"bridge.py")],startup_timeout_sec=30)
if not Path(server["command"]).is_file():
    sys.exit("找不到项目虚拟环境")
servers = before.get("mcp_servers",{})
if "agent_bridge" in servers:
    if servers["agent_bridge"]!=server:
        sys.exit("已有不同配置，停止")
    sys.exit(0)
addition = "\n\n[mcp_servers.agent_bridge]\n"+"".join(f"{k} = {json.dumps(v,ensure_ascii=False)}\n" for k,v in server.items())
expected = {**before,"mcp_servers":{**servers,"agent_bridge":server}}
if tomllib.loads(raw.decode("utf-8-sig")+addition)!=expected:
    sys.exit("检查未通过")
backup = target.with_suffix(".toml.bridge-"+datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")+".bak")
shutil.copy2(target,backup)
if backup.read_bytes()!=raw or target.read_bytes()!=raw:
    sys.exit("原文件发生变化")
with target.open("ab") as f:
    f.write(addition.encode())
assert tomllib.loads(target.read_text(encoding="utf-8-sig"))==expected
print("backup",backup,"preserved",len(servers))
