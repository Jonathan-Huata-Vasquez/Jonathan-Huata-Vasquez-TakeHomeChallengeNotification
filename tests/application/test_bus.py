import asyncio
from dataclasses import dataclass
from typing import assert_type

import pytest

from app.application.bus import Bus, Command, HandlerNotRegistered, Query


@dataclass(frozen=True)
class Shout(Command[str]):
    text: str


@dataclass(frozen=True)
class CountWords(Query[int]):
    text: str


class ShoutHandler:
    async def handle(self, message: Shout) -> str:
        return message.text.upper()


class CountWordsHandler:
    async def handle(self, message: CountWords) -> int:
        return len(message.text.split())


class FailingShoutHandler:
    async def handle(self, message: Shout) -> str:
        raise ValueError("boom")


def test_dispatches_to_the_handler_registered_for_that_type() -> None:
    bus = Bus()
    bus.register(Shout, ShoutHandler())

    result = asyncio.run(bus.dispatch(Shout(text="hola")))

    assert result == "HOLA"


def test_routes_each_message_to_its_own_handler() -> None:
    bus = Bus()
    bus.register(Shout, ShoutHandler())
    bus.register(CountWords, CountWordsHandler())

    assert asyncio.run(bus.dispatch(Shout(text="hola"))) == "HOLA"
    assert asyncio.run(bus.dispatch(CountWords(text="uno dos tres"))) == 3


def test_dispatch_returns_the_type_declared_by_the_message() -> None:
    bus = Bus()
    bus.register(CountWords, CountWordsHandler())

    result = asyncio.run(bus.dispatch(CountWords(text="uno dos")))

    assert_type(result, int)
    assert result == 2


def test_fails_if_there_is_no_handler_for_the_type() -> None:
    with pytest.raises(HandlerNotRegistered, match="Shout"):
        asyncio.run(Bus().dispatch(Shout(text="hola")))


def test_lets_handler_exceptions_through() -> None:
    bus = Bus()
    bus.register(Shout, FailingShoutHandler())

    with pytest.raises(ValueError, match="boom"):
        asyncio.run(bus.dispatch(Shout(text="hola")))
