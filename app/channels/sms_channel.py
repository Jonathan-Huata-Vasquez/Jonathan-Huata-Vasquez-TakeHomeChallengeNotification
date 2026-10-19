import logging
import re

from app.channels.channel import Channel
from app.channels.channel_strategy import ChannelMessage, ChannelStrategy
from app.channels.exceptions import ChannelValidationError
from app.channels.simulation import simulate_delivery

logger = logging.getLogger(__name__)
MAX_SMS_LENGTH = 160
E164_PATTERN = re.compile(r"\+[1-9][0-9]{7,14}")


class SmsChannel(ChannelStrategy):
    def validate(self, message: ChannelMessage) -> None:
        if E164_PATTERN.fullmatch(message.recipient) is None:
            raise ChannelValidationError(
                "Recipient must be a phone number in E.164 format, e.g. +5491112345678"
            )

        if len(message.content) > MAX_SMS_LENGTH:
            raise ChannelValidationError(
                f"The SMS content exceeded the maximum ({MAX_SMS_LENGTH})."
            )

    async def send(self, message: ChannelMessage, attempt: int) -> None:
        await simulate_delivery(channel=Channel.SMS, message=message, attempt=attempt)
