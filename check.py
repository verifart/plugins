"""Validate the checked-in marketplaces and plugins without network access."""
import json
from pathlib import Path

ENVIRONMENTS = {
    "verifart-demo": ("Verifart Demo", "https://demo.verifart.cat"),
    "verifart": ("Verifart Producció", "https://app.verifart.cat"),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


for catalog in (Path(".agents/plugins/marketplace.json"), Path(".claude-plugin/marketplace.json")):
    entries = read(catalog)["plugins"]
    assert sorted(entry["name"] for entry in entries) == sorted(ENVIRONMENTS), catalog
    for entry in entries:
        source = entry["source"]
        if isinstance(source, dict):
            assert source["source"] == "local", catalog
            source = source["path"]
        assert source == "./plugins/" + entry["name"], catalog

for name, (label, origin) in ENVIRONMENTS.items():
    root = Path("plugins", name)
    version = read(root / "plugin.json")["version"]
    for manifest in ("plugin.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json"):
        plugin = read(root / manifest)
        assert plugin["name"] == name and plugin["version"] == version, root / manifest
    for config, transport in (("mcp.json", "streamable-http"), (".mcp.json", "http")):
        servers = read(root / config)["mcpServers"]
        assert servers == {name: {"type": transport, "url": origin + "/mcp"}}, root / config
    for skill in ("general", "importar"):
        path = root / "skills" / skill / "SKILL.md"
        assert f"Entorn: {label} ({origin})" in path.read_text(encoding="utf-8"), path
    assert (root / "skills/importar/references/format-arxiu.md").is_file(), root
    print(name, version, origin)
