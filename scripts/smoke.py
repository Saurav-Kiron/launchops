"""Exercise the real PostgreSQL/Docker deployment through its HTTP proxy."""
import json
import urllib.request
from pathlib import Path

config = dict(line.split("=", 1) for line in Path(".env").read_text().splitlines() if "=" in line)
base = "http://127.0.0.1:8080"


def request(path, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(base + path, data=data, method=method,
                                 headers={"Content-Type": "application/json",
                                          "X-API-Key": config["API_KEY"]})
    with urllib.request.urlopen(req, timeout=10) as response:
        content = response.read()
        return json.loads(content) if content else None


assert request("/health/ready")["status"] == "ready"
item = request("/api/applications", "POST", {"company": "Smoke Test", "role": "DevOps"})
item_id = item["id"]
try:
    assert any(row["id"] == item_id for row in request("/api/applications"))
    result = request(f"/api/applications/{item_id}", "PUT",
                     {"company": "Smoke Test", "role": "DevOps", "status": "Interview"})
    assert result["status"] == "Interview"
finally:
    request(f"/api/applications/{item_id}", "DELETE")
print("Container smoke test passed: ready, create, read, update, delete")
