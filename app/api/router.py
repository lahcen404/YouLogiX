"""Main API router."""

from fastapi import APIRouter

from app.modules.chatbot.router import router as chatbot_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(chatbot_router)