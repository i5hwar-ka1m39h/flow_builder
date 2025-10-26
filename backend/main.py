import uuid
from contextlib import asynccontextmanager

from fastapi import APIRouter, Depends, FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy import String, select
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker,
                                    create_async_engine)
from sqlalchemy.orm import Mapped, declarative_base, mapped_column

DATABASE_URL = "postgresql+asyncpg://postgres:password@localhost:5432/mydb"


engine = create_async_engine(DATABASE_URL, echo=True)

AsyncSessionLocal = async_sessionmaker(
    bind=engine, class_=AsyncSession, expire_on_commit=False
)
# is this types related to db ?
Base = declarative_base()


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


class User(Base):
    __tablename__ = "user_data"
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(50))
    email: Mapped[str] = mapped_column(String(100))
    password: Mapped[str] = mapped_column(String(100))


# is this types related to the resonse and request?
class User_create(BaseModel):
    name: str
    email: EmailStr
    password: str


class User_read(BaseModel):
    id: uuid.UUID
    email: EmailStr
    name: str

    #class Config:  # what is this config and why i am not getting the autocomplete for it?
     #   orm_mode = True
    model_config = {"from_attributes":True}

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


# i coded this stuff but it is giving me errors because on events are deprecated how can i fix it also not getting autocomplete for the base.metadata.create_all
@asynccontextmanager
async def lifespan(app:FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(title="flow engine backend", lifespan=lifespan)
app.include_router(router)
