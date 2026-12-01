from unittest.mock import patch

from sqlalchemy.exc import OperationalError


def test_health_and_home(client):
    assert client.get("/health/live").json()["status"] == "alive"
    assert client.get("/health/ready").status_code == 200
    assert "LaunchOps" in client.get("/").text


def test_authentication(client):
    assert client.get("/api/applications").status_code == 401
    assert client.get("/api/applications", headers={"X-API-Key": "wrong"}).status_code == 401
    assert client.post("/api/applications", json={}).status_code == 401


def test_full_lifecycle_and_pagination(client, headers):
    body = {"company": "Example Ltd", "role": "DevOps Intern", "status": "Applied"}
    created = client.post("/api/applications", json=body, headers=headers)
    assert created.status_code == 201
    item_id = created.json()["id"]
    assert client.get("/api/applications", headers=headers).json()[0]["company"] == "Example Ltd"
    assert client.get("/api/applications?offset=1", headers=headers).json() == []
    body["status"] = "Interview"
    assert client.put(f"/api/applications/{item_id}", json=body,
                      headers=headers).json()["status"] == "Interview"
    assert client.delete(f"/api/applications/{item_id}", headers=headers).status_code == 204
    assert client.get("/api/applications", headers=headers).json() == []
    assert client.delete(f"/api/applications/{item_id}", headers=headers).status_code == 404
    assert client.put(f"/api/applications/{item_id}", json=body,
                      headers=headers).status_code == 404


def test_input_validation(client, headers):
    for body in [
        {"company": " ", "role": "DevOps"},
        {"company": "Example", "role": "DevOps", "status": "invalid"},
        {"company": "x" * 121, "role": "DevOps"},
        {"company": "Example", "role": "DevOps", "unexpected": True},
    ]:
        assert client.post("/api/applications", json=body, headers=headers).status_code == 422
    assert client.get("/api/applications?limit=10000", headers=headers).status_code == 422


def test_readiness_detects_database_failure(client):
    with patch("sqlalchemy.orm.Session.execute",
               side_effect=OperationalError("SELECT 1", {}, Exception("offline"))):
        assert client.get("/health/ready").status_code == 503


def test_data_survives_new_request(client, headers):
    client.post("/api/applications", json={"company": "Persistent", "role": "Intern"},
                headers=headers)
    assert len(client.get("/api/applications", headers=headers).json()) == 1
