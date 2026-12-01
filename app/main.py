from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db import create_db_and_tables
from app.routers import auth, chat


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

app = FastAPI(title="LLM Gateway",lifespan=lifespan)

app.include_router(chat.router)
app.include_router(auth.router)


@app.get("/health")
async def health_check():
    return {"status": "ok"}
