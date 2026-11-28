from typing import Any

from httpx import AsyncClient


def payload(**overrides: Any) -> dict[str, Any]:
    base = {
        "channel": "email",
        "recipient": "ana@example.com",
        "title": "Hola",
        "content": "Contenido",
    }
    return {**base, **overrides}


async def create_notification(
    client: AsyncClient, headers: dict[str, str], **overrides: Any
) -> str:
    response = await client.post("/notifications", json=payload(**overrides), headers=headers)
    assert response.status_code == 201
    notification_id: str = response.json()["id"]
    return notification_id
