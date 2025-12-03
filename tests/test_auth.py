import pytest


@pytest.mark.asyncio
async def test_register_and_login_flow(client):
    register_payload = {
        "email": "admin@example.com",
        "full_name": "Admin User",
        "password": "VeryStrongPassword1!",
    }
    response = await client.post("/api/auth/register", json=register_payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == register_payload["email"]

    login_response = await client.post(
        "/api/auth/login",
        json={"email": register_payload["email"], "password": register_payload["password"]},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    me_response = await client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert me_response.status_code == 200
    assert me_response.json()["email"] == register_payload["email"]

