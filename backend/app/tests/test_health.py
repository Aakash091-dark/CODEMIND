from fastapi.testclient import TestClient


def test_health_endpoint_reports_api_status(client: TestClient) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "codemind-api",
        "environment": "development",
    }


def test_api_docs_are_available(client: TestClient) -> None:
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "/api/v1/health" in response.json()["paths"]
