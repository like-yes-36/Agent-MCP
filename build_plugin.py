"""Build a desktop plugin ZIP and local marketplace without any user state."""
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "plugins" / "agent-bridge"
OUTPUT = ROOT / "dist"
PACKAGE = OUTPUT / "plugins" / "agent-bridge"
MARKET = OUTPUT / ".agents" / "plugins" / "marketplace.json"


def build():
    manifest = json.loads((SOURCE/"plugin.json").read_text(encoding="utf8"))
    name = manifest["name"]
    interface = manifest["extensions"]["com.openai"]["interface"]
    assert len(interface["shortDescription"]) <= 30 and name == PACKAGE.name
    listing = {"name":"agent-bridge-local","interface":{"displayName":"Agent Bridge Local"},
               "plugins":[{"name":name,"source":{"source":"local","path":"./plugins/"+name},
                           "policy":{"installation":"AVAILABLE","authentication":"ON_INSTALL"},
                           "category":interface["category"]}]}
    MARKET.parent.mkdir(parents=True, exist_ok=True)
    MARKET.write_text(json.dumps(listing,indent=2),encoding="utf8")
    files = {n: SOURCE/n for n in ("plugin.json","mcp.json","launch.py","assets/icon.svg",
                                   "skills/agent-bridge/SKILL.md","README.md")}
    files["LICENSE"] = ROOT/"LICENSE"
    for n in ("bridge.py","worker.py","index.html","review.yml","requirements.txt","start.cmd",
              "demo/add.py","demo/test_add.py"):
        files["server/"+n] = ROOT/n
    archive = OUTPUT / f"{name}-{manifest['version']}.zip"
    with ZipFile(archive,"w",ZIP_DEFLATED) as z:
        for rel,src in files.items():
            if src.is_symlink() or not src.resolve().is_relative_to(ROOT):
                raise ValueError(rel)
            target = PACKAGE/rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(src.read_bytes())
            z.write(target,name+"/"+rel)
    with ZipFile(archive) as z:
        assert not z.testzip()
        assert set(z.namelist()) == {name+"/"+n for n in files}
        for rel,src in files.items():
            assert z.read(name+"/"+rel) == src.read_bytes()
    print(archive)


if __name__ == "__main__":
    build()
