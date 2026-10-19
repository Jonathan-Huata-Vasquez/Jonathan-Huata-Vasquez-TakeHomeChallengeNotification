import logging

from email_validator import EmailNotValidError, validate_email

from app.channels.channel import Channel
from app.channels.channel_strategy import ChannelMessage, ChannelStrategy
from app.channels.exceptions import ChannelValidationError
from app.channels.simulation import simulate_delivery

logger = logging.getLogger(__name__)


class EmailChannel(ChannelStrategy):
    def validate(self, message: ChannelMessage) -> None:
        try:
            validate_email(message.recipient, check_deliverability=False)
        except EmailNotValidError as exc:
            raise ChannelValidationError(str(exc)) from exc

    async def send(self, message: ChannelMessage, attempt: int) -> None:
        await simulate_delivery(channel=Channel.EMAIL, message=message, attempt=attempt)
