import pytest
from fastapi.testclient import TestClient
from main import app 

client = TestClient(app)

def test_ping():
    response = client.get("/ping")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_secure_without_key():
    response = client.get("/secure")
    assert response.status_code == 401
    assert response.json()["detail"] == "API key is required"

def test_secure_with_valid_key():
    # Use the API key from your .env (or fallback)
    response = client.get("/secure", headers={"X-API-Key": "my-secret-api-key-123"})
    assert response.status_code == 200
    assert response.json() == {"message": "You have access!"}

def test_secure_with_invalid_key():
    response = client.get("/secure", headers={"X-API-Key": "wrong-key"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid API key"