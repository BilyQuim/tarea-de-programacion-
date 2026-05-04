from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.sqlalchemy import SessionLocal
from app.graphql.pubsub import pubsub, UserEvent
from app.graphql.user_types import UserType
from app.models.user import User
from app.schemas.user import UserSchema

router = APIRouter()


# Dependencia para obtener la sesión de BD
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# GET ALL USERS
@router.get("/users", response_model=list[UserSchema])
async def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users


# CREATE USER
@router.post("/users", response_model=UserSchema)
async def create_user(user: UserSchema, db: Session = Depends(get_db)):
    new_user = User(
        id=user.id,
        name=user.name,
        email=user.email,
        puesto=user.puesto,
        antiguedad=user.antiguedad,
        area=user.area
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    await pubsub.publish(UserEvent(operation="CREACION", user=UserType.from_pydantic(UserSchema.model_validate(new_user)), user_id=new_user.id))
    return new_user


# UPDATE USER
@router.put("/users/{user_id}", response_model=UserSchema)
async def update_user(user_id: int, user: UserSchema, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()

    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    db_user.name = user.name
    db_user.email = user.email
    db_user.puesto = user.puesto
    db_user.antiguedad = user.antiguedad
    db_user.area = user.area

    db.commit()
    db.refresh(db_user)

    await pubsub.publish(UserEvent(operation="MODIFICACION", user=UserType.from_pydantic(UserSchema.model_validate(db_user)), user_id=user_id))
    return db_user


# GET USER BY ID
@router.get("/users/{user_id}", response_model=UserSchema)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


# DELETE USER
@router.delete("/users/{user_id}")
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    deleted_user = UserType.from_pydantic(UserSchema.model_validate(user))
    db.delete(user)
    db.commit()

    await pubsub.publish(UserEvent(operation="ELIMINACION", user=deleted_user, user_id=user_id))
    return {"message": "User deleted"}
