from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.routers import chat
from app.db import create_db_and_tables

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

app = FastAPI(title="LLM Gateway",lifespan=lifespan)

app.include_router(chat.router)




@app.get("/health")
async def health_check():
    return {"status": "ok"}
