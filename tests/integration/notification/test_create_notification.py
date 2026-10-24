from typing import Any

import pytest
from httpx import AsyncClient

LONG_CONTENT = "x" * 161
PUSH_TOKEN = "fcm_token_abcdefghijklmnopqrstuvwxyz012345"



def payload(**overrides: Any) -> dict[str, Any]:
    base = {
        "channel": "email",
        "recipient": "ana@example.com",
        "title": "Hola",
        "content": "Contenido",
    }
    return {**base, **overrides}

@pytest.mark.parametrize(
    "overrides",
    [
        pytest.param({"channel": "email", "recipient": "ana@example.com"}, id="email"),
        pytest.param({"channel": "sms", "recipient": "+5491122334455"}, id="sms"),
        pytest.param({"channel": "push", "recipient": PUSH_TOKEN}, id="push"),
    ],
)
async def test_create_notification_returns_201(
    client: AsyncClient, auth_headers: dict[str, str], overrides: dict[str, str]
) -> None:
    body = payload(**overrides)

    response = await client.post("/notifications", json=body, headers=auth_headers)

    assert response.status_code == 201
    created = response.json()
    assert created["channel"] == body["channel"]
    assert created["recipient"] == body["recipient"]
    assert created["title"] == body["title"]
    assert created["content"] == body["content"]
    assert created["created_at"] == created["updated_at"]


@pytest.mark.parametrize(
    "overrides",
    [
        pytest.param({"channel": "email", "recipient": "ana@"}, id="email-invalid-recipient"),
        pytest.param({"channel": "sms", "recipient": "1122334455"}, id="sms-without-plus"),
        pytest.param(
            {"channel": "sms", "recipient": "+5491122334455", "content": LONG_CONTENT},
            id="sms-content-too-long",
        ),
        pytest.param({"channel": "push", "recipient": "token#corto"}, id="push-invalid-token"),
    ],
)
async def test_create_notification_with_invalid_channel_data_returns_400(
    client: AsyncClient, auth_headers: dict[str, str], overrides: dict[str, str]
) -> None:
    response = await client.post("/notifications", json=payload(**overrides), headers=auth_headers)

    assert response.status_code == 400
    assert isinstance(response.json()["detail"], str)


@pytest.mark.parametrize(
    "overrides",
    [
        pytest.param({"channel": "fax"}, id="unknown-channel"),
        pytest.param({"title": ""}, id="empty-title"),
    ],
)
async def test_create_notification_with_invalid_schema_returns_400(
    client: AsyncClient, auth_headers: dict[str, str], overrides: dict[str, str]
) -> None:
    response = await client.post("/notifications", json=payload(**overrides), headers=auth_headers)

    assert response.status_code == 400
    assert isinstance(response.json()["detail"], list)


async def test_create_notification_without_token_returns_401(client: AsyncClient) -> None:
    response = await client.post("/notifications", json=payload())

    assert response.status_code == 401


async def test_created_notification_is_listed(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    created = await client.post("/notifications", json=payload(), headers=auth_headers)

    response = await client.get("/notifications", headers=auth_headers)

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [created.json()["id"]]