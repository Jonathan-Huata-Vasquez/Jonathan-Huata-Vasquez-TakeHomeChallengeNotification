import asyncio
import logging

from email_validator import EmailNotValidError, validate_email

from app.channels.channel_strategy import ChannelMessage, ChannelStrategy
from app.channels.exceptions import ChannelValidationError

logger = logging.getLogger(__name__)

class EmailChannel(ChannelStrategy):
    
    
    def validate(self, message: ChannelMessage) -> None: 
        try:
            validate_email(message.recipient, check_deliverability=False)
        except EmailNotValidError as exc:
            raise ChannelValidationError(str(exc)) from exc
    
    async def send(self, message: ChannelMessage, attempt: int) -> None:
        await asyncio.sleep(0.1)
        logger.info('title: %s, attempt: %s',message.title, attempt)
        
