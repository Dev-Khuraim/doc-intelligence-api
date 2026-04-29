def test_root(client):
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["service"] == "Document Intelligence API"


def test_health(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"


def test_supported_formats(client):
    r = client.get("/api/v1/supported-formats")
    assert r.status_code == 200
    data = r.json()
    assert ".pdf" in data["file_formats"]
    assert "invoice" in data["document_types"]
