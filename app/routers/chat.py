from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from app.llm import generate


class ChatRequest(BaseModel):
    model: Literal["basic","premium"]
    prompt: str

class ChatResponse(BaseModel):
    model: Literal["basic","premium"]
    response: str

router = APIRouter()


@router.post("/chat",tags=["chat"],response_model=ChatResponse)
async def chat(chat_request: ChatRequest):
    response = generate(model=chat_request.model, prompt=chat_request.prompt)
    return ChatResponse(model=chat_request.model, response=response)
