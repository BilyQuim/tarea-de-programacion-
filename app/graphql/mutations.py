import strawberry
from sqlalchemy.orm import Session

from app.database.sqlalchemy import SessionLocal
from app.models.user import User
from app.schemas.user import UserSchema
from app.graphql.user_types import UserType
from app.graphql.user_inputs import UserInput
from app.graphql.pubsub import pubsub, UserEvent


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@strawberry.type
class Mutation:

    @strawberry.mutation
    async def create_user(self, data: UserInput) -> UserType:
        db = next(get_db())

        new_user = User(
            id=data.id,
            name=data.name,
            email=data.email,
            puesto=data.puesto,
            antiguedad=data.antiguedad,
            area=data.area
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        created_user = UserType.from_pydantic(UserSchema.model_validate(new_user))
        await pubsub.publish(UserEvent(operation="CREACION", user=created_user, user_id=new_user.id))

        return created_user

    @strawberry.mutation
    async def update_user(self, id: int, data: UserInput) -> UserType:
        db = next(get_db())

        user = db.query(User).filter(User.id == id).first()
        if not user:
            raise Exception("User not found")

        user.name = data.name
        user.email = data.email
        user.puesto = data.puesto
        user.antiguedad = data.antiguedad
        user.area = data.area

        db.commit()
        db.refresh(user)

        updated_user = UserType.from_pydantic(UserSchema.model_validate(user))
        await pubsub.publish(UserEvent(operation="MODIFICACION", user=updated_user, user_id=id))

        return updated_user

    @strawberry.mutation
    async def delete_user(self, id: int) -> bool:
        db = next(get_db())

        user = db.query(User).filter(User.id == id).first()
        if not user:
            return False

        deleted_user = UserType.from_pydantic(UserSchema.model_validate(user))
        db.delete(user)
        db.commit()

        await pubsub.publish(UserEvent(operation="ELIMINACION", user=deleted_user, user_id=id))

        return True
