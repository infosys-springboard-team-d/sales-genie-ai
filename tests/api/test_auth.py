from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from api.auth import create_initial_admin


def test_signup_requires_admin_approval_before_login(isolated_app) -> None:
    app, engine, _request = isolated_app
    client = TestClient(app)

    signup = client.post(
        "/api/v1/auth/signup",
        json={"email": "Sales.User@Example.test", "password": "long-test-password"},
    )
    assert signup.status_code == 201
    assert "administrator must approve" in signup.json()["message"].lower()

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "sales.user@example.test", "password": "long-test-password"},
    )
    assert login.status_code == 403
    assert login.json()["error"]["code"] == "ACCOUNT_PENDING_APPROVAL"

    protected = client.get("/api/v1/leads")
    assert protected.status_code == 401

    with Session(engine) as session, session.begin():
        create_initial_admin(session, "admin@example.test", "long-admin-password")

    admin_login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.test", "password": "long-admin-password"},
    )
    assert admin_login.status_code == 200
    admin_headers = {
        "Authorization": f"Bearer {admin_login.json()['access_token']}"
    }

    requests = client.get(
        "/api/v1/admin/user-requests", headers=admin_headers
    )
    assert requests.status_code == 200
    pending_user = requests.json()[0]
    assert pending_user["email"] == "sales.user@example.test"

    approval = client.post(
        f"/api/v1/admin/user-requests/{pending_user['user_id']}/approve",
        headers=admin_headers,
    )
    assert approval.status_code == 200
    assert approval.json()["status"] == "approved"

    member_login = client.post(
        "/api/v1/auth/login",
        json={"email": "sales.user@example.test", "password": "long-test-password"},
    )
    assert member_login.status_code == 200
    member_headers = {
        "Authorization": f"Bearer {member_login.json()['access_token']}"
    }
    assert client.get("/api/v1/leads", headers=member_headers).status_code == 200
    assert (
        client.get("/api/v1/admin/user-requests", headers=member_headers).status_code
        == 403
    )

    logout = client.post("/api/v1/auth/logout", headers=member_headers)
    assert logout.status_code == 200
    assert client.get("/api/v1/leads", headers=member_headers).status_code == 401


def test_health_is_public_and_signup_cannot_assign_admin(isolated_app) -> None:
    app, _engine, _request = isolated_app
    client = TestClient(app)

    assert client.get("/health").json() == {"status": "ok"}
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "email": "member@example.test",
            "password": "long-member-password",
            "role": "admin",
        },
    )
    assert response.status_code == 422
