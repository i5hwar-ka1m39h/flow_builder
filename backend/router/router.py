from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.db import get_db
from model.model import User
from schema.schema import User_create, User_read

router = APIRouter(prefix="/users", tags=["Users"])  # what are the tags in the router


@router.post("/", response_model=User_read)
async def create_user(user: User_create, db: AsyncSession = Depends(get_db)):

    result = await db.execute(select(User).where(User.email == user.email))
    existingUser = (
        result.scalar_one_or_none()
    )  # what is scaler one or none also explain scalers.all

    if existingUser:
        raise HTTPException(
            status_code=400, detail="email already in use"
        )  # explain the raise.

    new_user = User(name=user.name, email=user.email, password=user.password)
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user  # do we only return json or can we add extra things like message in the response.


@router.get("/", response_model=list[User_read])
async def get_users(db: AsyncSession = Depends(get_db)):

    result = await db.execute(select(User))
    users = result.scalars().all()
    return users
