from app.delivery.application.commands.send_delivery import SendDeliveryCommand, SendDeliveryHandler
from app.delivery.infrastructure.persistence.sqlalchemy.delivery_repository import (
    SqlAlchemyDeliveryRepository,
)
from app.delivery.public import SendDelivery
from app.main.channels_wiring import provide_channel_registry
from app.shared.database import SQLAlchemyUnitOfWork, async_session


async def run_send_delivery(command: SendDeliveryCommand) -> None:
    async with async_session() as session:
        handler = SendDeliveryHandler(
            delivery_repository=SqlAlchemyDeliveryRepository(session=session),
            unit_of_work=SQLAlchemyUnitOfWork(session),
            channel_registry=provide_channel_registry(),
        )
        await handler.handle(command=command)


_check: SendDelivery = run_send_delivery
