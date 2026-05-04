import strawberry
from app.graphql.pubsub import pubsub, UserEvent
from app.graphql.user_types import UserEventType


@strawberry.type
class Subscription:

    @strawberry.subscription
    async def user_events(self, operation: str | None = None) -> UserEventType:
        async for event in pubsub.subscribe():
            if operation is None or event.operation == operation:
                yield UserEventType(
                    operation=event.operation,
                    user=event.user,
                    user_id=event.user_id
                )
