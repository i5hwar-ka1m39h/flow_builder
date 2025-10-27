from contextlib import asynccontextmanager

from fastapi import FastAPI

from db.db import engine
from model.model import Base
from router.router import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(title="flow engine backend", lifespan=lifespan)
app.include_router(router)
