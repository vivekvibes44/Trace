from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.audit import AuditLog

ANALYST_PASSWORD = "synthetic-analyst-password"


def test_admin_provisions_analyst_and_revokes_all_sessions(
    app, client, admin, sign_in, mutation_headers,
):
    administrator = sign_in(client, admin).json()
    admin_id = administrator["user"]["id"]
    admin_headers = mutation_headers(administrator)
    accounts = []
    for username in ("alice", "bob"):
        credentials = {"username": username, "password": ANALYST_PASSWORD}
        created = client.post("/api/users", json=credentials, headers=admin_headers)
        assert created.status_code == 201
        user = created.json()
        assert user["role"] == "analyst" and "password_hash" not in user
        accounts.append((credentials, user["id"]))

    alice, alice_id = accounts[0]
    _, bob_id = accounts[1]
    with (
        TestClient(app, base_url="http://localhost") as alice_client,
        TestClient(app, base_url="http://localhost") as second_client,
    ):
        alice_session = sign_in(alice_client, alice).json()
        sign_in(second_client, alice)
        alice_headers = mutation_headers(alice_session)
        assert alice_client.get(f"/api/users/{alice_id}").status_code == 200
        assert alice_client.get(f"/api/users/{bob_id}").status_code == 403
        assert alice_client.get(f"/api/users/{admin_id}").status_code == 403
        assert client.get(f"/api/users/{bob_id}").status_code == 200
        payload = {"username": "elevated", "password": ANALYST_PASSWORD, "role": "administrator"}
        assert alice_client.post("/api/users", json=payload, headers=alice_headers).status_code == 403
        assert client.post("/api/users", json=payload, headers=admin_headers).status_code == 422
        revoke_admin = f"/api/users/{admin_id}/revoke-sessions"
        assert alice_client.post(revoke_admin, headers=alice_headers).status_code == 403
        revoke_alice = f"/api/users/{alice_id}/revoke-sessions"
        assert client.post(revoke_alice, headers=admin_headers).status_code == 204
        assert client.post(revoke_alice, headers=admin_headers).status_code == 204
        assert alice_client.get("/api/auth/me").status_code == 401
        assert second_client.get("/api/auth/me").status_code == 401
        assert client.get("/api/auth/me").status_code == 200
    with Session(app.state.engine) as db:
        rows = db.scalars(select(AuditLog).where(AuditLog.actor_id == alice_id)).all()
        denied = {row.action for row in rows if row.outcome == "denied"}
        assert denied >= {"auth.role", "auth.resource"}
        revocations = db.scalars(select(AuditLog).where(AuditLog.action == "users.revoke_sessions")).all()
        assert len(revocations) == 2 and all(row.target_user_id == alice_id for row in revocations)
