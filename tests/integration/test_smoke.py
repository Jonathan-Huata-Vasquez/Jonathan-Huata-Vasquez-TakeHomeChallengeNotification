from httpx import AsyncClient


async def test_health(client: AsyncClient) -> None:
    response = await client.get("/health")
    assert response.status_code == 200


async def test_register_first(client: AsyncClient) -> None:
    response = await client.post(
        "/auth/register", json={"email": "same@example.com", "password": "Password123!"}
    )
    assert response.status_code == 201


async def test_register_again_after_cleanup(client: AsyncClient) -> None:
    response = await client.post(
        "/auth/register", json={"email": "same@example.com", "password": "Password123!"}
    )
    assert response.status_code == 201
