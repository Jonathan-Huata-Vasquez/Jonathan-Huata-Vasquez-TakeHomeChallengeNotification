from collections.abc import Awaitable, Callable

from app.delivery.application.commands.send_delivery import SendDeliveryCommand
from app.delivery.domain.exceptions import DeliveryAlreadyInProgressError

__all__ = ["DeliveryAlreadyInProgressError", "SendDelivery", "SendDeliveryCommand"]

type SendDelivery = Callable[[SendDeliveryCommand], Awaitable[None]]
