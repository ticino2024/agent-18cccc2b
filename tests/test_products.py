import pytest


async def create_user_and_token(client):
    await client.post(
        "/api/auth/register",
        json={
            "email": "owner@example.com",
            "full_name": "Owner",
            "password": "OwnerPassword1!",
        },
    )
    login = await client.post(
        "/api/auth/login",
        json={"email": "owner@example.com", "password": "OwnerPassword1!"},
    )
    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_product_crud_flow(client):
    headers = await create_user_and_token(client)

    create_payload = {
        "name": "Test Product",
        "description": "A comprehensive description",
        "price": 25.5,
        "quantity": 10,
        "threshold": 2,
    }
    create_resp = await client.post("/api/products/", json=create_payload, headers=headers)
    assert create_resp.status_code == 201
    product = create_resp.json()
    product_id = product["id"]
    assert product["inventory"]["quantity"] == 10

    list_resp = await client.get("/api/products/")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1

    update_resp = await client.patch(
        f"/api/products/{product_id}",
        json={"price": 30.0, "quantity": 5},
        headers=headers,
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["inventory"]["quantity"] == 5

    delete_resp = await client.delete(f"/api/products/{product_id}", headers=headers)
    assert delete_resp.status_code == 204
    empty_list = await client.get("/api/products/")
    assert empty_list.json() == []

