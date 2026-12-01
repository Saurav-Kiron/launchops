"""Generate URL-safe credentials without overwriting existing ones."""
import os
import secrets
from pathlib import Path

target = Path(__file__).resolve().parent.parent / ".env"
if target.exists():
    raise SystemExit(".env already exists; keeping your existing credentials.")
content = (
    f"POSTGRES_PASSWORD={secrets.token_hex(24)}\n"
    f"API_KEY={secrets.token_hex(24)}\n"
    "BIND_ADDRESS=127.0.0.1\nHTTP_PORT=8080\n"
)
with target.open("x", encoding="utf-8") as handle:
    handle.write(content)
if os.name != "nt":
    target.chmod(0o600)
print("Created .env. Keep it private. Read API_KEY there to use the tracker.")
