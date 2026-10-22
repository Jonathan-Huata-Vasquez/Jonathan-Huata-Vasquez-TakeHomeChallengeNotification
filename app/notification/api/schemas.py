import datetime
import uuid

from pydantic import BaseModel, Field

from app.channels.channel import Channel


class CreateNotificationRequest(BaseModel):
    channel: Channel
    recipient: str = Field(min_length=1)
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)


class NotificationResponse(BaseModel):
    id: uuid.UUID
    channel: Channel
    recipient: str = Field(min_length=1)
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)
    created_at: datetime.datetime
    updated_at: datetime.datetime
