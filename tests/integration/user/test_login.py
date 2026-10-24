from httpx import AsyncClient

CREDENTIALS = {"email": "ana@example.com", "password": "Password123!"}


async def test_login_returns_bearer_token(client: AsyncClient) -> None:
    await client.post("/auth/register", json=CREDENTIALS)

    response = await client.post("/auth/login", json=CREDENTIALS)

    assert response.status_code == 200
    body = response.json()
    assert body["access_token"]
    assert body["token_type"].lower() == "bearer"


async def test_login_errors_are_indistinguishable(client: AsyncClient) -> None:
    await client.post("/auth/register", json=CREDENTIALS)

    wrong_password = await client.post(
        "/auth/login", json={"email": CREDENTIALS["email"], "password": "WrongPassword1!"}
    )
    unknown_email = await client.post(
        "/auth/login", json={"email": "nobody@example.com", "password": "Password123!"}
    )

    assert wrong_password.status_code == 401
    assert unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


