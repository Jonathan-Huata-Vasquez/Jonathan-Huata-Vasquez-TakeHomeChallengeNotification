import datetime
import uuid
from dataclasses import dataclass

from app.channels.channel import Channel
from app.channels.channel_strategy import ChannelMessage
from app.channels.registry import ChannelRegistry
from app.notification.application.commands.ports.notification_repository import (
    NotificationRepository,
)
from app.notification.domain.entities.notification import Notification
from app.notification.domain.entities.notification_version import NotificationVersion
from app.shared.ids import new_id
from app.shared.unit_of_work import UnitOfWork


@dataclass(frozen=True)
class CreateNotificationCommand:
    user_id: uuid.UUID
    channel: Channel
    recipient: str
    title: str
    content: str


class CreateNotificationHandler:
    def __init__(
        self,
        notification_repository: NotificationRepository,
        unit_of_work: UnitOfWork,
        channel_registry: ChannelRegistry,
    ) -> None:
        self._notification_repository = notification_repository
        self._unit_of_work = unit_of_work
        self._channel_registry = channel_registry

    async def handle(self, command: CreateNotificationCommand) -> NotificationVersion:
        channel_message = ChannelMessage(
            content=command.content, title=command.title, recipient=command.recipient
        )
        strategy = self._channel_registry.get(command.channel)
        strategy.validate(channel_message)
        now = datetime.datetime.now(datetime.UTC)
        notification = Notification(id=new_id(), user_id=command.user_id, created_at=now)
        version = NotificationVersion(
            id=new_id(),
            channel=command.channel,
            notification_id=notification.id,
            created_at=now,
            recipient=command.recipient,
            title=command.title,
            content=command.content,
        )
        await self._notification_repository.add(notification=notification, version=version)
        await self._unit_of_work.commit()
        return version
