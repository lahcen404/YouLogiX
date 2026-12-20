"""API routes for the chatbot module."""

from fastapi import APIRouter, Depends

from app.core.dependencies import get_chatbot_service
from app.modules.chatbot.schemas import ChatRequest, ChatResponse
from app.modules.chatbot.service import ChatbotService

router = APIRouter(prefix="/chatbot", tags=["Chatbot"])


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    service: ChatbotService = Depends(get_chatbot_service),
) -> ChatResponse:
    """Receive a message and return the chatbot's answer."""

    answer = await service.get_response(request.message)

    return ChatResponse(answer=answer)