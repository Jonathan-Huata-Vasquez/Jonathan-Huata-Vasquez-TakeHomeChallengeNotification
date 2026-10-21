import asyncio
import logging
import uuid

from sqlalchemy import text

import app.delivery.infrastructure.persistence.sqlalchemy.models.delivery
import app.notification.infrastructure.persistence.sqlalchemy.models.notification
import app.notification.infrastructure.persistence.sqlalchemy.models.notification_version
import app.user.infrastructure.persistence.sqlalchemy.models.user  # noqa: F401
from app.channels.channel import Channel
from app.delivery.application.commands.send_delivery import (
    SendDeliveryCommand,
    SendDeliveryHandler,
)
from app.delivery.infrastructure.persistence.sqlalchemy.delivery_repository import (
    SqlAlchemyDeliveryRepository,
)
from app.main.channels_wiring import provide_channel_registry
from app.shared.database import SQLAlchemyUnitOfWork, async_session


async def send(version_id: uuid.UUID, content: str) -> None:
    async with async_session() as session:
        handler = SendDeliveryHandler(
            delivery_repository=SqlAlchemyDeliveryRepository(session),
            unit_of_work=SQLAlchemyUnitOfWork(session),
            channel_registry=provide_channel_registry(),
        )
        await handler.handle(
            SendDeliveryCommand(
                version_id=version_id,
                channel=Channel.EMAIL,
                recipient="ana@example.com",
                title="Hola",
                content=content,
            )
        )


async def main() -> None:
    async with async_session() as s:
        await s.execute(text("DELETE FROM deliveries"))
        await s.commit()
        rows = (
            (await s.execute(text("SELECT id FROM notification_versions LIMIT 2"))).scalars().all()
        )
    v1, v2 = rows

    print("\n--- 1. v1 con [FAIL], intento 1: tiene que fallar ---")
    await send(v1, "Hola [FAIL]")
    print("\n--- 2. v1 con [FAIL], intento 2: tiene que salir bien ---")
    await send(v1, "Hola [FAIL]")
    print("\n--- 3. v2 sin [FAIL]: tiene que salir bien ---")
    await send(v2, "Hola")

    async with async_session() as s:
        result = await s.execute(
            text("SELECT version_id, status, error FROM deliveries ORDER BY started_at")
        )
        print("\n--- Resultado en deliveries ---")
        for row in result:
            print(row)


logging.basicConfig(level=logging.INFO)
asyncio.run(main())
