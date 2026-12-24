import re
import uuid

import pytest
from fastapi.testclient import TestClient

from app.auth import users
from app.auth.users import hash_password, normalize_username, username_error, verify_password


def test_password_hash_roundtrip():
    stored = hash_password("mashina2024")
    assert stored.startswith("scrypt$") and "mashina2024" not in stored
    assert verify_password("mashina2024", stored)
    assert not verify_password("mashina2025", stored)
    assert not verify_password("anything", None)
    assert hash_password("same") != hash_password("same")


@pytest.mark.parametrize("raw, ok", [("ali_99", True), ("@Ali", True), ("ab", False), ("ali bek", False),
                                     ("алибек", False), ("admin", False), ("a" * 25, False)])
def test_username_rules(raw, ok):
    assert (username_error(normalize_username(raw)) is None) == ok


def db_available() -> bool:
    try:
        users.ensure_schema()
        return True
    except Exception:
        return False


@pytest.fixture
def client():
    if not db_available():
        pytest.skip("database not running")
    from app.web import app
    return TestClient(app)


def csrf(client: TestClient, path: str) -> str:
    return re.search(r'name="csrf" value="([^"]+)"', client.get(path).text).group(1)


def test_guest_is_redirected_to_login(client):
    response = client.get("/", headers={"accept": "text/html"}, follow_redirects=False)
    assert response.status_code == 303 and response.headers["location"] == "/auth/login"
    assert client.post("/gradio_api/queue/join", json={}).status_code == 401


def test_register_login_logout(client):
    name = f"t_{uuid.uuid4().hex[:10]}"
    email = f"{name}@example.com"
    try:
        form = {"email": email, "username": name, "password": "mashina2024", "password2": "mashina2024"}
        assert client.post("/auth/register", data=form).status_code == 400
        form["csrf"] = csrf(client, "/auth/register")
        response = client.post("/auth/register", data=form, follow_redirects=False)
        assert response.status_code == 303 and response.headers["location"] == "/"
        assert client.get("/auth/login", follow_redirects=False).status_code == 303
        client.get("/auth/logout", follow_redirects=False)
        assert client.get("/", headers={"accept": "text/html"}, follow_redirects=False).status_code == 303

        token = csrf(client, "/auth/register")
        again = client.post("/auth/register", data={**form, "csrf": token, "email": f"x{email}"})
        assert again.status_code == 400 and "band" in again.text

        token = csrf(client, "/auth/login")
        bad = client.post("/auth/login", data={"login": name, "password": "wrong-pass", "csrf": token})
        assert bad.status_code == 401
        ok = client.post("/auth/login", data={"login": email.upper(), "password": "mashina2024", "csrf": token},
                         follow_redirects=False)
        assert ok.status_code == 303 and ok.headers["location"] == "/"
    finally:
        users.delete_user(email)
        users.delete_user(f"x{email}")
