import asyncio
from dataclasses import dataclass
from typing import AsyncIterator, Literal

from app.graphql.user_types import UserType

EventOperation = Literal["CREACION", "MODIFICACION", "ELIMINACION"]


@dataclass
class UserEvent:
    operation: EventOperation
    user: UserType | None = None
    user_id: int | None = None


class PubSub:
    def __init__(self) -> None:
        self._subscribers: list[asyncio.Queue[UserEvent]] = []

    async def publish(self, event: UserEvent) -> None:
        for queue in list(self._subscribers):
            await queue.put(event)

    async def subscribe(self) -> AsyncIterator[UserEvent]:
        queue: asyncio.Queue[UserEvent] = asyncio.Queue()
        self._subscribers.append(queue)
        try:
            while True:
                event = await queue.get()
                yield event
        finally:
            self._subscribers.remove(queue)


pubsub = PubSub()
