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

def test_create_note():
    payload = {
        "title": "Test note",
        "body": "Content",
        "tags": ["test", "api"]
    }
    response = client.post(
        "/notes",
        json=payload,
        headers={"X-API-Key": "my-secret-api-key-123"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["body"] == payload["body"]
    assert data["tags"] == payload["tags"]
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data

def test_list_notes():
    # First create a note
    client.post("/notes", json={"title":"A", "body":"B", "tags":["test"]}, headers={"X-API-Key": "my-secret-api-key-123"})
    response = client.get("/notes", headers={"X-API-Key": "my-secret-api-key-123"})
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0

def test_list_notes_filter_keyword():
    # Create two notes
    client.post("/notes", json={"title":"Hello world", "body":"This is a note", "tags":[]}, headers={"X-API-Key": "my-secret-api-key-123"})
    client.post("/notes", json={"title":"Goodbye", "body":"Another note", "tags":[]}, headers={"X-API-Key": "my-secret-api-key-123"})
    response = client.get("/notes?keyword=hello", headers={"X-API-Key": "my-secret-api-key-123"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert "Hello world" in data[0]["title"]

def test_list_notes_filter_tag():
    client.post("/notes", json={"title":"Tagged", "body":"Content", "tags":["important"]}, headers={"X-API-Key": "my-secret-api-key-123"})
    client.post("/notes", json={"title":"Not tagged", "body":"Content", "tags":["other"]}, headers={"X-API-Key": "my-secret-api-key-123"})
    response = client.get("/notes?tag=important", headers={"X-API-Key": "my-secret-api-key-123"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Tagged"
    