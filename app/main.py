from fastapi import FastAPI

from app.routers import chat

app = FastAPI(title="LLM Gateway")

app.include_router(chat.router)


@app.get("/health")
async def health_check():
    return {"status": "ok"}
