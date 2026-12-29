"""Validate the checked-in marketplaces and plugins without network access."""
import argparse
import json
from pathlib import Path

ENVIRONMENTS = {
    "verifart-demo": ("Verifart Demo", "https://demo.verifart.cat"),
    "verifart": ("Verifart Producció", "https://app.verifart.cat"),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--docs", type=Path, help="Also compare with a local Verifart docs directory")
docs = parser.parse_args().docs

for catalog in (Path(".agents/plugins/marketplace.json"), Path(".claude-plugin/marketplace.json")):
    entries = read(catalog)["plugins"]
    assert sorted(entry["name"] for entry in entries) == sorted(ENVIRONMENTS), catalog
    for entry in entries:
        source = entry["source"]
        if isinstance(source, dict):
            assert source["source"] == "local", catalog
            source = source["path"]
        assert source == "./plugins/" + entry["name"], catalog

instructions = {}
for name, (label, origin) in ENVIRONMENTS.items():
    root = Path("plugins", name)
    version = read(root / "plugin.json")["version"]
    for manifest in ("plugin.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json"):
        plugin = read(root / manifest)
        assert plugin["name"] == name and plugin["version"] == version, root / manifest
    for config, transport in (("mcp.json", "streamable-http"), (".mcp.json", "http")):
        servers = read(root / config)["mcpServers"]
        assert servers == {name: {"type": transport, "url": origin + "/mcp"}}, root / config
    skills = {}
    for skill in ("general", "importar"):
        path = root / "skills" / skill / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        environment = f"Entorn: {label} ({origin}). Utilitza només el servidor {name} per a aquest entorn."
        assert environment in text.splitlines(), path
        skills[skill] = text.replace(environment, "")
    guide = root / "skills/importar/references/format-arxiu.md"
    skills["archive"] = guide.read_text(encoding="utf-8")
    instructions[name] = skills
    print(name, version, origin)

shared = instructions["verifart"]
for key, content in shared.items():
    assert instructions["verifart-demo"][key] == content, f"El contingut de {key} difereix entre entorns"

if docs:
    source = (docs / "public/format-arxiu.md").read_text(encoding="utf-8")
    # The plugin ships the archive reference alone, so link to the published API guide.
    expected = source.replace("](api.md#", "](https://verifart.cat/docs/api/#")
    assert shared["archive"] == expected, "Revisa la guia format-arxiu.md"

    tools = {}
    for methods in read(docs / "openapi.json")["paths"].values():
        for operation in methods.values():
            for requirement in operation.get("security", []):
                if "oauth2" in requirement:
                    skill = "importar" if "archive:import" in requirement["oauth2"] else "general"
                    tools[operation["operationId"]] = skill
    assert tools, "No hi ha operacions amb OAuth"
    missing = [name for name, skill in tools.items() if f"`{name}`" not in shared[skill]]
    assert not missing, f"Falten les eines {missing} a les skills"
    print(f"{len(tools)} eines amb OAuth i format d’intercanvi verificats")
