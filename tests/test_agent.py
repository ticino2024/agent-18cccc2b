import pytest


async def auth_headers(client):
    await client.post(
        "/api/auth/register",
        json={
            "email": "agent@example.com",
            "full_name": "Agent Tester",
            "password": "AgentPass123!",
        },
    )
    login = await client.post(
        "/api/auth/login",
        json={"email": "agent@example.com", "password": "AgentPass123!"},
    )
    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_agent_query_returns_simulated_response(client):
    headers = await auth_headers(client)
    payload = {"user_id": "tester-1", "message": "What are our payment policies?"}
    response = await client.post("/api/agent/query", json=payload, headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert body["user_id"] == payload["user_id"]
    assert "Simulated response" in body["response"]

