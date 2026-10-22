import uuid

from fastapi import APIRouter, BackgroundTasks, HTTPException, status

from app.channels.exceptions import ChannelValidationError
from app.delivery.public import SendDeliveryCommand
from app.notification.api.dependencies import (
    CreateNotificationHandlerDep,
    GetNotificationHandlerDep,
    ListNotificationsHandlerDep,
    SendDeliveryDep,
)
from app.notification.api.schemas import CreateNotificationRequest, NotificationResponse
from app.notification.application.commands.create_notification import CreateNotificationCommand
from app.notification.application.queries.get_notification import GetNotificationQuery
from app.notification.application.queries.list_notifications import ListNotificationsQuery
from app.notification.domain.exceptions import NotificationNotFoundError
from app.shared.security.dependency import CurrentUserIdDep

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_notification(
    body: CreateNotificationRequest,
    user_id: CurrentUserIdDep,
    handler: CreateNotificationHandlerDep,
    background_tasks: BackgroundTasks,
    send_delivery: SendDeliveryDep,
) -> NotificationResponse:
    cmd = CreateNotificationCommand(
        user_id=user_id,
        channel=body.channel,
        recipient=body.recipient,
        title=body.title,
        content=body.content,
    )
    try:
        result = await handler.handle(command=cmd)
    except ChannelValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    background_tasks.add_task(
        send_delivery,
        SendDeliveryCommand(
            version_id=result.id,
            channel=result.channel,
            recipient=result.recipient,
            title=result.title,
            content=result.content,
        ),
    )
    return NotificationResponse(
        id=result.notification_id,
        channel=result.channel,
        created_at=result.created_at,
        title=result.title,
        content=result.content,
        recipient=result.recipient,
        updated_at=result.created_at,
    )


@router.get("")
async def list_notifications(
    user_id: CurrentUserIdDep, handler: ListNotificationsHandlerDep
) -> list[NotificationResponse]:
    query = ListNotificationsQuery(user_id=user_id)
    result = await handler.handle(query)

    return [NotificationResponse.model_validate(notification_view) for notification_view in result]


@router.get("/{notification_id}")
async def get_notification(
    user_id: CurrentUserIdDep, notification_id: uuid.UUID, handler: GetNotificationHandlerDep
) -> NotificationResponse:
    query = GetNotificationQuery(user_id=user_id, notification_id=notification_id)
    try:
        notification_view = await handler.handle(query)
    except NotificationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return NotificationResponse.model_validate(notification_view)
