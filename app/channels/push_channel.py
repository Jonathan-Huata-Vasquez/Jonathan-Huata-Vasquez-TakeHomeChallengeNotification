import logging
import re

from app.channels.channel import Channel
from app.channels.channel_strategy import ChannelMessage, ChannelStrategy
from app.channels.exceptions import ChannelValidationError
from app.channels.simulation import simulate_delivery

logger = logging.getLogger(__name__)
DEVICE_TOKEN_PATTERN = re.compile(r"[A-Za-z0-9:_-]{32,255}")


class PushChannel(ChannelStrategy):
    def validate(self, message: ChannelMessage) -> None:
        if DEVICE_TOKEN_PATTERN.fullmatch(message.recipient) is None:
            raise ChannelValidationError(
                "Recipient must be a device token of 32 to 255 characters "
                "(letters, digits, ':', '_' or '-')"
            )

    async def send(self, message: ChannelMessage, attempt: int) -> None:
        await simulate_delivery(channel=Channel.PUSH, message=message, attempt=attempt)
