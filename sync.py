"""Build the Desktop marketplace from the two public Verifart releases."""
import io
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

SKILLS = ("skills/general/SKILL.md", "skills/importar/SKILL.md",
          "skills/importar/references/format-arxiu.md")
SCOPES = [f"{resource}:read" for resource in
          ("contacts", "services", "quotes", "delivery-notes", "invoices", "purchases")]


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build(name, host, label, subtitle):
    origin = f"https://{host}.verifart.cat"
    url = origin + "/verifart-chatgpt.zip"
    root = Path("plugins", name)
    with urlopen(Request(url, headers={"User-Agent": "Verifart-Marketplace/1.0"}), timeout=30) as response:
        if response.url != url:
            raise ValueError("Unexpected redirect")
        data = response.read(2_000_000)
    with ZipFile(io.BytesIO(data)) as archive:
        if (sorted(archive.namelist()) != sorted(["plugin.json", "mcp.json", *SKILLS])
                or sum(item.file_size for item in archive.infolist()) > 2_000_000):
            raise ValueError("Unexpected package layout")
        plugin = json.loads(archive.read("plugin.json"))
        if plugin["name"] != name or not re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"]):
            raise ValueError("Unexpected plugin identity")
        auth = dict(type="oauth", authorizationUrl=origin + "/api/oauth/authorize",
                    tokenUrl=origin + "/api/oauth/token", registrationUrl=origin + "/mcp/register",
                    client={"mode": "dcr"}, defaultScopes=SCOPES)
        server = dict(type="streamable-http", url=origin + "/mcp",
                      extensions={"com.openai": {"auth": auth}})
        mcp = json.loads(archive.read("mcp.json"))
        if mcp["mcpServers"] != {name: server}:
            raise ValueError("Unexpected MCP endpoint, permissions or authentication")
        for path in SKILLS:
            text = archive.read(path).decode("utf-8")
            if path.endswith("SKILL.md") and f"Entorn: {label} ({origin})" not in text:
                raise ValueError("Skill belongs to another environment")
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")

    assets = root / "assets"
    assets.mkdir(exist_ok=True)
    (assets / "verifart.png").write_bytes(Path("verifart.png").read_bytes())
    icon = "./assets/verifart.png"
    ui = dict(displayName=label, shortDescription=subtitle, developerName="Verifart",
              category="Productivity", capabilities=["Read", "Write"], logo=icon,
              composerIcon=icon, defaultPrompt=f"Consulta els meus pressupostos a {label}.")
    base = dict(name=name, version=plugin["version"] + "+desktop.1", author={"name": "Verifart"},
                description=f"{label} · Consulta contactes i factures, prepara pressupostos i importa històrics.")
    save(root / "plugin.json", {"$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
                                **base, "extensions": {"com.openai": {"interface": ui}}})
    # Desktop discovers OAuth via MCP metadata and rejects extra server fields.
    save(root / "mcp.json", {"$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
                             "mcpServers": {name: {"type": "streamable-http", "url": origin + "/mcp"}}})
    # Compatibility with clients that read Codex manifests.
    save(root / ".codex-plugin/plugin.json", dict(**base, skills="./skills/",
                                                  mcpServers="./.mcp.json", interface=ui))
    save(root / ".mcp.json", {"mcpServers": {name: {"type": "http", "url": origin + "/mcp"}}})
    save(root / ".claude-plugin/plugin.json", base)
    print(label, plugin["version"], origin)
    return dict(name=name, source=dict(source="local", path=f"./{root}"),
                policy=dict(installation="AVAILABLE", authentication="ON_INSTALL"),
                category="Productivity")


if __name__ == "__main__":
    entries = [
        build("verifart-demo", "demo", "Verifart Demo", "Proves amb dades fictícies"),
        build("verifart", "app", "Verifart Producció", "Facturació real del negoci"),
    ]
    save(Path(".agents/plugins/marketplace.json"),
         dict(name="verifart", interface=dict(displayName="Verifart"), plugins=entries))

    save(Path(".claude-plugin/marketplace.json"),
         dict(name="verifart", owner=dict(name="Verifart"),
              metadata=dict(description="Connectors MCP de Verifart per a la demo i la facturació real."),
              plugins=[dict(name=e["name"], source=e["source"]["path"]) for e in entries]))
