import datetime
import logging
import uuid
from dataclasses import dataclass

from app.channels.channel import Channel
from app.channels.channel_strategy import ChannelMessage
from app.channels.exceptions import ChannelDeliveryError
from app.channels.registry import ChannelRegistry
from app.delivery.application.commands.ports.delivery_repository import DeliveryRepository
from app.delivery.domain.entities.delivery import Delivery
from app.shared.ids import new_id
from app.shared.unit_of_work import UnitOfWork

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SendDeliveryCommand:
    version_id: uuid.UUID
    channel: Channel
    recipient: str
    title: str
    content: str


class SendDeliveryHandler:
    def __init__(
        self,
        delivery_repository: DeliveryRepository,
        unit_of_work: UnitOfWork,
        channel_registry: ChannelRegistry,
    ) -> None:
        self._delivery_repository = delivery_repository
        self._unit_of_work = unit_of_work
        self._channel_registry = channel_registry

    async def handle(self, command: SendDeliveryCommand) -> None:
        delivery = Delivery.start(
            id=new_id(),
            version_id=command.version_id,
            started_at=datetime.datetime.now(datetime.UTC),
        )
        await self._delivery_repository.add(delivery)
        attempt = await self._delivery_repository.count_by_version(command.version_id)
        await self._unit_of_work.commit()
        strategy = self._channel_registry.get(command.channel)
        channel_message = ChannelMessage(
            recipient=command.recipient, title=command.title, content=command.content
        )
        try:
            await strategy.send(message=channel_message, attempt=attempt)
        except ChannelDeliveryError as exc:
            logger.warning("Delivery %s failed: %s", delivery.id, exc)
            delivery.mark_failed(str(exc))
        except Exception as exc:
            logger.exception("Unexpected error in delivery %s", delivery.id)
            delivery.mark_failed(type(exc).__name__)
        else:
            delivery.mark_succeeded()

        await self._delivery_repository.update(delivery)
        await self._unit_of_work.commit()
