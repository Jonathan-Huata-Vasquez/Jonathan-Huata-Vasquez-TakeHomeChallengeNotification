from typing import Any, Protocol


class HandlerNotRegistered(Exception):
    pass


class Message[R]:
    """Base of commands and queries. R is the type its handler returns."""


class Command[R](Message[R]):
    pass


class Query[R](Message[R]):
    pass


class Handler[M, R](Protocol):
    async def handle(self, message: M) -> R: ...


class Bus:
    def __init__(self) -> None:
        self._handlers: dict[type, Handler[Any, Any]] = {}

    def register[M: Message[Any]](self, message_type: type[M], handler: Handler[M, Any]) -> None:
        self._handlers[message_type] = handler

    async def dispatch[R](self, message: Message[R]) -> R:
        handler = self._handlers.get(type(message))
        if handler is None:
            raise HandlerNotRegistered(type(message).__name__)
        result: R = await handler.handle(message)
        return result
