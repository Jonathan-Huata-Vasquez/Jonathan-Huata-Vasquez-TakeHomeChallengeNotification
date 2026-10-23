import logging

from app.delivery.application.commands.send_delivery import SendDeliveryHandler
from app.delivery.infrastructure.persistence.sqlalchemy.delivery_repository import (
    SqlAlchemyDeliveryRepository,
)
from app.delivery.infrastructure.persistence.sqlalchemy.readers.delivery_reader import (
    SqlAlchemyDeliveryReader,
)
from app.delivery.public import (
    DeliveryAlreadyInProgressError,
    DeliveryReader,
    SendDelivery,
    SendDeliveryCommand,
)
from app.main.channels_wiring import provide_channel_registry
from app.shared.database import SessionDep, SQLAlchemyUnitOfWork, async_session

logger = logging.getLogger(__name__)


async def run_send_delivery(command: SendDeliveryCommand) -> None:
    try:
        async with async_session() as session:
            handler = SendDeliveryHandler(
                delivery_repository=SqlAlchemyDeliveryRepository(session=session),
                unit_of_work=SQLAlchemyUnitOfWork(session),
                channel_registry=provide_channel_registry(),
            )

            await handler.handle(command=command)
    except DeliveryAlreadyInProgressError as exc:
        logger.warning("Delivery skipped: %s", exc)
    except Exception:
        logger.exception("Background delivery failed for version %s", command.version_id)


_check: SendDelivery = run_send_delivery


def provide_send_delivery() -> SendDelivery:
    return run_send_delivery


def provide_get_delivery_reader(session: SessionDep) -> DeliveryReader:
    return SqlAlchemyDeliveryReader(session)
