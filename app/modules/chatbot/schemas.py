"""Pydantic schemas for chatbot requests and responses."""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Data sent by a user to the chatbot."""

    message: str = Field(
        min_length=1,
        max_length=2000,
        description="The user's message to send to the chatbot.",
    )


class ChatResponse(BaseModel):
    """Answer returned by the chatbot."""

    answer: str = Field(
        description="The chatbot's response to the user's message.",
    )
