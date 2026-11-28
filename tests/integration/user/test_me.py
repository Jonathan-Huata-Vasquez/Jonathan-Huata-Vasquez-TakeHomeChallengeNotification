from httpx import AsyncClient


async def test_me_returns_current_user_id(client: AsyncClient) -> None:
    credentials = {"email": "ana@example.com", "password": "Password123!"}
    register = await client.post("/auth/register", json=credentials)
    login = await client.post("/auth/login", json=credentials)
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    response = await client.get("/auth/me", headers=headers)

    assert response.status_code == 200
    assert response.json()["user_id"] == register.json()["id"]


async def test_me_without_token_returns_401(client: AsyncClient) -> None:
    response = await client.get("/auth/me")

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


async def test_me_with_invalid_token_returns_401(client: AsyncClient) -> None:
    response = await client.get("/auth/me", headers={"Authorization": "Bearer not-a-jwt"})

    assert response.status_code == 401
