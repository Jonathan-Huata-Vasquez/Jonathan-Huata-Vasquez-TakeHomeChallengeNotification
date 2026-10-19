from collections.abc import Mapping

from app.channels.channel import Channel
from app.channels.channel_strategy import ChannelStrategy
from app.channels.exceptions import ChannelNotRegisteredError


class ChannelRegistry:
    def __init__(self, strategies: Mapping[Channel, ChannelStrategy]):
        self._strategies = dict(strategies)

    def get(self, channel: Channel) -> ChannelStrategy:
        strategy = self._strategies.get(channel)
        if strategy is None:
            raise ChannelNotRegisteredError(f"The channel {channel} is not registered")

        return strategy

    def registered_channels(self) -> frozenset[Channel]:
        return frozenset(self._strategies)
