import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from app.channels.channel import Channel
from app.channels.channel_strategy import ChannelMessage
from app.channels.registry import ChannelRegistry
from app.notification.application.commands.ports.notification_repository import (
    NotificationRepository,
)
from app.notification.domain.entities.notification import Notification
from app.notification.domain.entities.notification_version import NotificationVersion
from app.notification.domain.exceptions import NotificationNotFoundError, NotificationUnchangedError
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


@dataclass(frozen=True)
class EditNotificationResult:
    notification: Notification
    version: NotificationVersion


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

    async def handle(self, command: EditNotificationCommand) -> EditNotificationResult:
        notification = await self._notification_repository.get_by_id(command.notification_id)
        if notification is None or not notification.is_available(command.user_id):
            raise NotificationNotFoundError(command.notification_id)

        current = await self._notification_repository.get_current_version(command.notification_id)

        new_version = NotificationVersion(
            id=new_id(),
            notification_id=command.notification_id,
            created_at=datetime.now(UTC),
            channel=command.channel,
            recipient=command.recipient,
            title=command.title,
            content=command.content,
        )
        if new_version.has_same_content(current):
            raise NotificationUnchangedError(notification_id=command.notification_id)

        strategy = self._channel_registry.get(command.channel)
        channel_message = ChannelMessage(
            recipient=command.recipient, title=command.title, content=command.content
        )
        strategy.validate(channel_message)

        await self._notification_repository.add_version(new_version)
        await self._unit_of_work.commit()
        return EditNotificationResult(notification=notification, version=new_version)
