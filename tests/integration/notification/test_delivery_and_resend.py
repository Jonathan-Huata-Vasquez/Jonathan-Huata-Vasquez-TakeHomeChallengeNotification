from typing import Any

from httpx import AsyncClient

from tests.integration.notification.helpers import create_notification, payload


async def get_deliveries(
    client: AsyncClient, headers: dict[str, str], notification_id: str
) -> list[dict[str, Any]]:
    response = await client.get(f"/notifications/{notification_id}/deliveries", headers=headers)
    assert response.status_code == 200
    deliveries: list[dict[str, Any]] = response.json()
    return deliveries


async def test_delivery_succeeds_without_fail_marker(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    notification_id = await create_notification(client, auth_headers, content="Hola")

    deliveries = await get_deliveries(client, auth_headers, notification_id)

    assert [d["status"] for d in deliveries] == ["succeeded"]
    assert deliveries[0]["error"] is None


async def test_delivery_fails_with_fail_marker(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    notification_id = await create_notification(client, auth_headers, content="Hola [FAIL]")

    deliveries = await get_deliveries(client, auth_headers, notification_id)

    assert [d["status"] for d in deliveries] == ["failed"]
    assert deliveries[0]["error"] == "Simulated provider failure"


async def test_resend_after_failure_succeeds(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    notification_id = await create_notification(client, auth_headers, content="Hola [FAIL]")

    response = await client.post(f"/notifications/{notification_id}/resends", headers=auth_headers)

    assert response.status_code == 202
    deliveries = await get_deliveries(client, auth_headers, notification_id)
    assert [d["status"] for d in deliveries] == ["succeeded", "failed"]


async def test_resend_after_success_returns_409(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    notification_id = await create_notification(client, auth_headers)

    response = await client.post(f"/notifications/{notification_id}/resends", headers=auth_headers)

    assert response.status_code == 409


async def test_edited_version_starts_again_at_attempt_one(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    notification_id = await create_notification(client, auth_headers, content="Hola")
    await client.put(
        f"/notifications/{notification_id}",
        json=payload(content="Editado [FAIL]"),
        headers=auth_headers,
    )

    deliveries = await get_deliveries(client, auth_headers, notification_id)

    assert [d["status"] for d in deliveries] == ["failed", "succeeded"]
    assert deliveries[0]["version_id"] != deliveries[1]["version_id"]


async def test_resend_unknown_notification_returns_404(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    response = await client.post(
        "/notifications/00000000-0000-7000-8000-000000000000/resends", headers=auth_headers
    )

    assert response.status_code == 404
