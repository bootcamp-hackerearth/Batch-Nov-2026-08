"""CORS: only the configured client origin is allowed."""


def test_cors_allows_the_client_origin(client):
    response = client.get("/api/v1/reconciliation", headers={"Origin": "http://localhost:3000"})
    assert response.headers["Access-Control-Allow-Origin"] == "http://localhost:3000"


def test_cors_refuses_other_origins(client):
    response = client.get("/api/v1/reconciliation", headers={"Origin": "http://evil.example"})
    assert "Access-Control-Allow-Origin" not in response.headers