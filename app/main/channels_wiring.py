from functools import lru_cache

from app.channels.channel import Channel
from app.channels.email_channel import EmailChannel
from app.channels.push_channel import PushChannel
from app.channels.registry import ChannelRegistry
from app.channels.sms_channel import SmsChannel


@lru_cache
def provide_channel_registry() -> ChannelRegistry:
    return ChannelRegistry(
        strategies={
            Channel.EMAIL: EmailChannel(),
            Channel.SMS: SmsChannel(),
            Channel.PUSH: PushChannel(),
        }
    )
