from collections.abc import Awaitable, Callable

from app.delivery.application.commands.send_delivery import SendDeliveryCommand
from app.delivery.application.queries.delivery_view import DeliveryView
from app.delivery.application.queries.ports.delivery_reader import DeliveryReader
from app.delivery.domain.delivery_status import DeliveryStatus
from app.delivery.domain.exceptions import DeliveryAlreadyInProgressError

__all__ = [
    "DeliveryAlreadyInProgressError",
    "DeliveryReader",
    "DeliveryStatus",
    "DeliveryView",
    "SendDelivery",
    "SendDeliveryCommand",
]

type SendDelivery = Callable[[SendDeliveryCommand], Awaitable[None]]
