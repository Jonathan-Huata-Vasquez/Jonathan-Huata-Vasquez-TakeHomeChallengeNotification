import asyncio
import logging

from app.channels.channel import Channel
from app.channels.channel_strategy import ChannelMessage
from app.channels.exceptions import ChannelDeliveryError

logger = logging.getLogger(__name__)
FAIL_MARKER = "[FAIL]"


async def simulate_delivery(channel: Channel, message: ChannelMessage, attempt: int) -> None:
    await asyncio.sleep(2)
    if FAIL_MARKER in message.content and attempt == 1:
        raise ChannelDeliveryError("Simulated provider failure")
    logger.info("Channel: %s, Title: %s, Attempt: %d", channel, message.title, attempt)
