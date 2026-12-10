"""Build the ChatGPT review ZIP from the same skills the repo marketplace installs."""
import argparse
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path, help="destination ZIP (must be a new file)")
output = parser.parse_args().output

# The public importer requires these fields. Codex CLI 0.172.0 rejects a
# portable server entry containing extensions, so its repo manifest relies
# on the same server's OAuth discovery document.
mcp = json.loads((root / "mcp.json").read_text())
mcp["mcpServers"]["synapdeck"]["extensions"] = {
    "com.openai": {
        "auth": {
            "type": "oauth",
            "client": {"mode": "dcr"},
            "authorizationUrl": "https://app.synapdeck.com/api/auth/oauth2/authorize",
            "tokenUrl": "https://app.synapdeck.com/api/auth/oauth2/token",
            "registrationUrl": "https://app.synapdeck.com/api/auth/oauth2/register",
            "baseScopes": ["mcp:read", "mcp:write", "offline_access"],
        }
    }
}

files = [root / "plugin.json", root / "LICENSE"]
for folder in ("assets", "skills"):
    files.extend(sorted((root / folder).rglob("*")))

with ZipFile(output, "x", compression=ZIP_DEFLATED) as archive:
    archive.writestr("mcp.json", json.dumps(mcp, indent=2) + "\n")
    for path in files:
        if path.is_symlink():
            raise ValueError(f"unexpected symlink in plugin: {path}")
        if path.is_file():
            archive.write(path, path.relative_to(root))
