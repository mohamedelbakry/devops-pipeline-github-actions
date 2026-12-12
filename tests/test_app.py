import pytest

from app import app, reset_store


@pytest.fixture()
def client():
    reset_store()
    app.config.update(TESTING=True)
    with app.test_client() as test_client:
        yield test_client


def test_healthz(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_index_lists_endpoints(client):
    body = client.get("/").get_json()
    assert body["service"] == "notes-api"
    assert "POST /api/notes" in body["endpoints"]


def test_list_is_empty_at_start(client):
    body = client.get("/api/notes").get_json()
    assert body == {"notes": [], "count": 0}


def test_create_then_read_note(client):
    created = client.post("/api/notes", json={"text": "first note"})
    assert created.status_code == 201
    note = created.get_json()
    assert note["id"] == 1
    assert note["text"] == "first note"

    fetched = client.get(f"/api/notes/{note['id']}")
    assert fetched.status_code == 200
    assert fetched.get_json()["text"] == "first note"

    assert client.get("/api/notes").get_json()["count"] == 1


@pytest.mark.parametrize("payload", [{}, {"text": ""}, {"text": "   "}, {"text": 42}])
def test_create_rejects_bad_payload(client, payload):
    response = client.post("/api/notes", json=payload)
    assert response.status_code == 400
    assert "text" in response.get_json()["error"]


def test_unknown_note_returns_404(client):
    response = client.get("/api/notes/999")
    assert response.status_code == 404
    assert response.get_json()["error"] == "note not found"
