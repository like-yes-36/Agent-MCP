"""Exercise the installed plugin in a separate Codex home without dispatching work."""
import asyncio
import json
import os
from pathlib import Path
import subprocess
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check():
    root = Path(__file__).resolve().parent
    env = dict(os.environ, CODEX_HOME=str(root/"state"/"plugin-check"))
    servers = json.loads(subprocess.check_output(["codex", "mcp", "list", "--json"], env=env))
    entry = next(s for s in servers if s["name"] == "agent_bridge")
    transport = entry["transport"]
    launcher = Path(transport["args"][0])
    assert launcher.resolve().is_relative_to(Path(env["CODEX_HOME"])/"plugins"/"cache")
    params = StdioServerParameters(command=transport["command"], args=transport["args"],
                                   cwd=launcher.parent, env=env)
    async with stdio_client(params) as (reader, writer), ClientSession(reader, writer) as client:
        await client.initialize()
        names = {tool.name for tool in (await client.list_tools()).tools}
        assert names == {"create_project","create_task","run_codex","run_deepseek","start_workflow",
                         "get_task_status","get_result","get_messages","stop_task","list_agents"}
        result = await client.call_tool("list_agents", {})
        assert not result.isError
        print("MCP tools:", len(names), result.content[0].text)


if __name__ == "__main__":
    asyncio.run(asyncio.wait_for(check(), 40))
