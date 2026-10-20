from fastapi import APIRouter, HTTPException, status

from app.channels.exceptions import ChannelValidationError
from app.notification.api.dependencies import CreateNotificationHandlerDep
from app.notification.api.schemas import CreateNotificationRequest, NotificationResponse
from app.notification.application.commands.create_notification import CreateNotificationCommand
from app.shared.security.dependency import CurrentUserIdDep

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_notification(
    body: CreateNotificationRequest,
    user_id: CurrentUserIdDep,
    handler: CreateNotificationHandlerDep,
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
        return NotificationResponse(
            id=result.id,
            channel=result.channel,
            createdAt=result.created_at,
            title=result.title,
            content=result.content,
            recipient=result.recipient,
        )
    except ChannelValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
