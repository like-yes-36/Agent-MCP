"""Run the configured Agent Bridge without copying its data into the plugin cache."""
import os
from pathlib import Path
import subprocess
import tomllib


def project_root():
    override = os.getenv("AGENT_BRIDGE_HOME")
    if override:
        return Path(override).resolve()
    config = Path.home() / ".codex" / "config.toml"
    if config.is_file():
        with config.open(encoding="utf-8-sig") as stream:
            servers = tomllib.loads(stream.read()).get("mcp_servers", {})
        args = servers.get("agent_bridge", {}).get("args", [])
        if len(args) == 1 and Path(args[0]).is_absolute() and Path(args[0]).name == "bridge.py":
            return Path(args[0]).resolve().parent
    return Path.home() / "Agent-MCP"


def main():
    root = project_root()
    python = root / ".venv" / "Scripts" / "python.exe"
    server = root / "bridge.py"
    if not all(p.is_file() for p in (python, server, root/"worker.py", root/"review.yml")):
        raise SystemExit("Set AGENT_BRIDGE_HOME to the prepared Agent-MCP directory. See README.md.")
    # Keep stdout exclusively for JSON-RPC. No shell or arbitrary config arguments.
    return subprocess.call([str(python), str(server)], cwd=root)


if __name__ == "__main__":
    raise SystemExit(main())
