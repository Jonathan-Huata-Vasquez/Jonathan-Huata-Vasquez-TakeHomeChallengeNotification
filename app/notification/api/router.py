import uuid

from fastapi import APIRouter, BackgroundTasks, HTTPException, Response, status

from app.channels.exceptions import ChannelValidationError
from app.delivery.public import SendDeliveryCommand
from app.notification.api.dependencies import (
    CreateNotificationHandlerDep,
    DeleteNotificationHandlerDep,
    EditNotificationHandlerDep,
    GetNotificationHandlerDep,
    ListNotificationDeliveriesHandlerDep,
    ListNotificationsHandlerDep,
    ResendNotificationHandlerDep,
    SendDeliveryDep,
)
from app.notification.api.schemas import (
    CreateNotificationRequest,
    DeliveryResponse,
    NotificationRequest,
    NotificationResponse,
)
from app.notification.application.commands.create_notification import CreateNotificationCommand
from app.notification.application.commands.delete_notification import DeleteNotificationCommand
from app.notification.application.commands.edit_notification import EditNotificationCommand
from app.notification.application.commands.resend_notification import ResendNotificationCommand
from app.notification.application.queries.get_notification import GetNotificationQuery
from app.notification.application.queries.list_notification_deliveries import (
    ListNotificationDeliveriesQuery,
)
from app.notification.application.queries.list_notifications import ListNotificationsQuery
from app.notification.domain.entities.notification_version import NotificationVersion
from app.notification.domain.exceptions import (
    NotificationHasDeliveryInProgressError,
    NotificationNotFoundError,
    NotificationNotResendableError,
    NotificationUnchangedError,
)
from app.shared.security.dependency import CurrentUserIdDep

router = APIRouter(prefix="/notifications", tags=["notifications"])


def _send_delivery_command(version: NotificationVersion) -> SendDeliveryCommand:
    return SendDeliveryCommand(
        version_id=version.id,
        channel=version.channel,
        recipient=version.recipient,
        title=version.title,
        content=version.content,
    )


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
        _send_delivery_command(version=result),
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


@router.put("/{notification_id}")
async def edit_notification(
    user_id: CurrentUserIdDep,
    notification_id: uuid.UUID,
    body: NotificationRequest,
    handler: EditNotificationHandlerDep,
    background_tasks: BackgroundTasks,
    send_delivery: SendDeliveryDep,
) -> NotificationResponse:
    command = EditNotificationCommand(
        notification_id=notification_id,
        user_id=user_id,
        channel=body.channel,
        recipient=body.recipient,
        title=body.title,
        content=body.content,
    )
    try:
        result = await handler.handle(command)
    except NotificationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except (NotificationUnchangedError, ChannelValidationError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    background_tasks.add_task(send_delivery, _send_delivery_command(version=result.version))
    return NotificationResponse(
        id=result.notification.id,
        created_at=result.notification.created_at,
        updated_at=result.version.created_at,
        channel=result.version.channel,
        recipient=result.version.recipient,
        title=result.version.title,
        content=result.version.content,
    )


@router.delete("/{notification_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_notification(
    user_id: CurrentUserIdDep,
    notification_id: uuid.UUID,
    handler: DeleteNotificationHandlerDep,
) -> None:

    command = DeleteNotificationCommand(notification_id=notification_id, user_id=user_id)
    try:
        await handler.handle(command)
    except NotificationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except NotificationHasDeliveryInProgressError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/{notification_id}/resends", status_code=status.HTTP_202_ACCEPTED)
async def resend_notification(
    user_id: CurrentUserIdDep,
    notification_id: uuid.UUID,
    handler: ResendNotificationHandlerDep,
    background_tasks: BackgroundTasks,
    send_delivery: SendDeliveryDep,
) -> Response:
    command = ResendNotificationCommand(user_id=user_id, notification_id=notification_id)
    try:
        current_version = await handler.handle(command)
    except NotificationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except NotificationNotResendableError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc

    background_tasks.add_task(send_delivery, _send_delivery_command(current_version))

    return Response(status_code=status.HTTP_202_ACCEPTED)


@router.get("/{notification_id}/deliveries")
async def list_notification_deliveries(
    user_id: CurrentUserIdDep,
    notification_id: uuid.UUID,
    handler: ListNotificationDeliveriesHandlerDep,
) -> list[DeliveryResponse]:
    query = ListNotificationDeliveriesQuery(notification_id=notification_id, user_id=user_id)

    try:
        delivery_views = await handler.handle(query)
    except NotificationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    return [DeliveryResponse.model_validate(delivery_view) for delivery_view in delivery_views]
