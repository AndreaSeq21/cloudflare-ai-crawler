"""
Tests for the backend API.
"""

import pytest
from backend.app import app


@pytest.fixture
def client():
    """Fixture for Flask test client."""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


class TestHealthEndpoint:
    """Test health check endpoint."""

    def test_health_check(self, client):
        """Test the /health endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json["status"] == "healthy"


class TestCrawlEndpoint:
    """Test crawl endpoint."""

    def test_crawl_missing_urls(self, client):
        """Test crawl endpoint without URLs."""
        response = client.post("/api/v1/crawl", json={})
        assert response.status_code == 400
        assert "error" in response.json

    def test_crawl_with_urls(self, client):
        """Test crawl endpoint with URLs."""
        response = client.post(
            "/api/v1/crawl",
            json={"urls": ["https://example.com"]}
        )
        assert response.status_code == 202
        assert response.json["status"] == "processing"
