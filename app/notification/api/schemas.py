import datetime
import uuid

from pydantic import BaseModel, ConfigDict, Field

from app.channels.channel import Channel
from app.delivery.public import DeliveryStatus


class CreateNotificationRequest(BaseModel):
    channel: Channel
    recipient: str = Field(min_length=1)
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    channel: Channel
    recipient: str = Field(min_length=1)
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)
    created_at: datetime.datetime
    updated_at: datetime.datetime


class NotificationRequest(BaseModel):
    channel: Channel
    recipient: str = Field(min_length=1)
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)


class DeliveryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    version_id: uuid.UUID
    status: DeliveryStatus
    error: str | None
    started_at: datetime.datetime
