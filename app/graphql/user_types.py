import strawberry
from strawberry.experimental.pydantic import type as pydantic_type
from app.schemas.user import UserSchema

@pydantic_type(model=UserSchema, all_fields=True)
class UserType:
    pass


@strawberry.type
class UserEventType:
    operation: str
    user: UserType | None
    user_id: int | None
