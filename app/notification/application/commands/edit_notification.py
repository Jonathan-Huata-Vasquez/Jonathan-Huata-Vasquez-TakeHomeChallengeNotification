import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from app.channels.channel import Channel
from app.channels.channel_strategy import ChannelMessage
from app.channels.registry import ChannelRegistry
from app.notification.application.commands.ports.notification_repository import (
    NotificationRepository,
)
from app.notification.domain.entities.notification_version import NotificationVersion
from app.notification.domain.exceptions import NotificationNotFoundError
from app.shared.ids import new_id
from app.shared.unit_of_work import UnitOfWork


@dataclass(frozen=True)
class EditNotificationCommand:
    user_id: uuid.UUID
    notification_id: uuid.UUID
    channel: Channel
    recipient: str
    title: str
    content: str


class EditNotificationHandler:
    def __init__(
        self,
        notification_repository: NotificationRepository,
        unit_of_work: UnitOfWork,
        channel_registry: ChannelRegistry,
    ) -> None:
        self._notification_repository = notification_repository
        self._unit_of_work = unit_of_work
        self._channel_registry = channel_registry

    async def handle(self, command: EditNotificationCommand) -> NotificationVersion:
        notification = await self._notification_repository.get_by_id(command.notification_id)
        if notification is None or not notification.is_available(command.user_id):
            raise NotificationNotFoundError(command.notification_id)

        strategy = self._channel_registry.get(command.channel)
        channel_message = ChannelMessage(
            recipient=command.recipient, title=command.title, content=command.content
        )
        strategy.validate(channel_message)

        new_version = NotificationVersion(
            id=new_id(),
            notification_id=command.notification_id,
            created_at=datetime.now(UTC),
            channel=command.channel,
            recipient=command.recipient,
            title=command.title,
            content=command.content,
        )

        await self._notification_repository.add_version(new_version)
        await self._unit_of_work.commit()
        return new_version
