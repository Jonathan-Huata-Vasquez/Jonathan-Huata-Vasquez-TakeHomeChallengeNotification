from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class ChannelMessage:
    recipient: str
    title: str
    content: str


class ChannelStrategy(ABC):
    @abstractmethod
    def validate(self, message: ChannelMessage) -> None: ...

    @abstractmethod
    async def send(self, message: ChannelMessage, attempt: int) -> None: ...
