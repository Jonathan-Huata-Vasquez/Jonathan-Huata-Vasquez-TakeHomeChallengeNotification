import pytest
from httpx import AsyncClient

VALID_PASSWORD = "Password123!"


async def test_register_returns_201(client: AsyncClient) -> None:
    response = await client.post(
        "/auth/register", json={"email": "ana@example.com", "password": VALID_PASSWORD}
    )

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "ana@example.com"
    assert "password" not in body


async def test_register_with_existing_email_returns_409(client: AsyncClient) -> None:
    await client.post(
        "/auth/register", json={"email": "ana@example.com", "password": VALID_PASSWORD}
    )

    response = await client.post(
        "/auth/register", json={"email": "ana@example.com", "password": VALID_PASSWORD}
    )

    assert response.status_code == 409


@pytest.mark.parametrize(
    "payload",
    [
        pytest.param(
            {"email": "no-es-email", "password": VALID_PASSWORD},
            id="invalid-email",
        ),
        pytest.param(
            {"email": "ana@example.com", "password": "123"},
            id="short-password",
        ),
        pytest.param(
            {"email": "ana@example.com"},
            id="missing-password",
        ),
        pytest.param(
            {"password": VALID_PASSWORD},
            id="missing-email",
        ),
    ],
)
async def test_register_with_invalid_data_returns_400(
    client: AsyncClient, payload: dict[str, str]
) -> None:
    response = await client.post("/auth/register", json=payload)

    assert response.status_code == 400
    assert isinstance(response.json()["detail"], list)


async def test_register_validation_error_does_not_echo_password(client: AsyncClient) -> None:
    rejected_password = "zq7"

    response = await client.post(
        "/auth/register", json={"email": "ana@example.com", "password": rejected_password}
    )

    assert response.status_code == 400
    assert rejected_password not in response.text
