"""White-box tests for register() in app.py (Task 2).
One test per independent path found from the control flow graph.
Run:  pytest tests/test_whitebox.py -v
"""
import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import app as campus  # noqa: E402


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(campus, "DB_PATH", tmp_path / "test.db")
    campus.init_db()
    campus.app.config.update(TESTING=True)
    with campus.app.test_client() as c:
        yield c


def post(client, username, password):
    return client.post("/register", data={"username": username, "password": password})


# Path 1: 1 -> 8 (request is GET)
def test_wb1_get_shows_form(client):
    r = client.get("/register")
    assert r.status_code == 200 and b"Create account" in r.data


# Path 2: 1 -> 2 -> 3 -> 5 (username shorter than 3)
def test_wb2_short_username(client):
    r = post(client, "ab", "abcd")
    assert r.status_code == 200
    assert b"Username must be at least 3 characters and password at least 4." in r.data


# Path 3: 1 -> 2 -> 3 -> 4 -> 5 (username ok, password shorter than 4)
def test_wb3_short_password(client):
    r = post(client, "abc", "abc")
    assert r.status_code == 200
    assert b"Username must be at least 3 characters and password at least 4." in r.data


# Path 4: 1 -> 2 -> 3 -> 4 -> 6 (valid data, insert works, redirect)
def test_wb4_successful_registration(client):
    r = post(client, "newuser", "pass1234")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/students")


# Path 5: 1 -> 2 -> 3 -> 4 -> 6 -> 7 -> 8 (duplicate username, IntegrityError)
def test_wb5_duplicate_username(client):
    post(client, "newuser", "pass1234")
    r = post(client, "newuser", "pass1234")
    assert r.status_code == 200
    assert b"Username already exists." in r.data
