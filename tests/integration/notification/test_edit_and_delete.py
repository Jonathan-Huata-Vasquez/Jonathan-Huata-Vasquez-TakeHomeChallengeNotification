import datetime

from httpx import AsyncClient
from sqlalchemy import text

from app.shared.database import engine
from tests.integration.notification.helpers import create_notification, payload

# --- Edit ---


async def test_edit_creates_new_version(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    notification_id = await create_notification(client, auth_headers)

    response = await client.put(
        f"/notifications/{notification_id}", json=payload(title="Nuevo"), headers=auth_headers
    )

    assert response.status_code == 200
    edited = response.json()
    assert edited["title"] == "Nuevo"
    created_at = datetime.datetime.fromisoformat(edited["created_at"])
    updated_at = datetime.datetime.fromisoformat(edited["updated_at"])
    assert updated_at > created_at

    current = await client.get(f"/notifications/{notification_id}", headers=auth_headers)
    assert current.json()["title"] == "Nuevo"


async def test_edit_without_changes_returns_400(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    notification_id = await create_notification(client, auth_headers)

    response = await client.put(
        f"/notifications/{notification_id}", json=payload(), headers=auth_headers
    )

    assert response.status_code == 400
    assert "no changes" in response.json()["detail"]


async def test_edit_with_invalid_channel_data_returns_400(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    notification_id = await create_notification(client, auth_headers)

    response = await client.put(
        f"/notifications/{notification_id}",
        json=payload(channel="sms", recipient="ana@example.com"),
        headers=auth_headers,
    )

    assert response.status_code == 400


async def test_edit_other_users_notification_returns_404(
    client: AsyncClient, auth_headers: dict[str, str], other_auth_headers: dict[str, str]
) -> None:
    notification_id = await create_notification(client, auth_headers)

    response = await client.put(
        f"/notifications/{notification_id}", json=payload(title="Nuevo"), headers=other_auth_headers
    )

    assert response.status_code == 404


# --- Delete ---


async def test_delete_hides_the_notification(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    notification_id = await create_notification(client, auth_headers)

    response = await client.delete(f"/notifications/{notification_id}", headers=auth_headers)

    assert response.status_code == 204
    assert (
        await client.get(f"/notifications/{notification_id}", headers=auth_headers)
    ).status_code == 404
    assert (await client.get("/notifications", headers=auth_headers)).json() == []


async def test_delete_twice_returns_404(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    notification_id = await create_notification(client, auth_headers)
    await client.delete(f"/notifications/{notification_id}", headers=auth_headers)

    response = await client.delete(f"/notifications/{notification_id}", headers=auth_headers)

    assert response.status_code == 404


async def test_delete_other_users_notification_returns_404(
    client: AsyncClient, auth_headers: dict[str, str], other_auth_headers: dict[str, str]
) -> None:
    notification_id = await create_notification(client, auth_headers)

    response = await client.delete(f"/notifications/{notification_id}", headers=other_auth_headers)

    assert response.status_code == 404


async def test_delete_with_delivery_in_progress_returns_409(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    notification_id = await create_notification(client, auth_headers)
    deliveries = await client.get(
        f"/notifications/{notification_id}/deliveries", headers=auth_headers
    )
    version_id = deliveries.json()[0]["version_id"]
    async with engine.begin() as conn:
        await conn.execute(
            text(
                "INSERT INTO deliveries (id, version_id, status, error, started_at) "
                "VALUES (gen_random_uuid(), :version_id, 'in_progress', NULL, now())"
            ),
            {"version_id": version_id},
        )

    response = await client.delete(f"/notifications/{notification_id}", headers=auth_headers)

    assert response.status_code == 409
