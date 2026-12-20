"""Service for sending user messages to the YouLogiX chatbot model."""

import httpx

from app.core.config import settings
from app.core.exceptions import AppException
from app.modules.chatbot.prompts import SYSTEM_PROMPT

MODEL_NAME = "qlora-ecommerce"
REQUEST_TIMEOUT = 30.0


class ChatbotService:
    """Communicate with the chatbot through vLLM's Chat Completions API."""

    async def get_response(self, message: str) -> str:
        """Send a message to vLLM and return its generated answer."""
        url = f"{settings.LLM_API_URL.rstrip('/')}/v1/chat/completions"
        request_data = {
            "model": MODEL_NAME,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": message},
            ],
            "temperature": 0.7,
            "max_tokens": 300,
        }

        try:
            async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
                response = await client.post(url, json=request_data)
                response.raise_for_status()
        except httpx.TimeoutException as exc:
            raise AppException(
                "The chatbot service timed out. Please try again later.",
                status_code=503,
            ) from exc
        except httpx.HTTPStatusError as exc:
            raise AppException(
                "The chatbot service could not process the request.",
                status_code=502,
            ) from exc
        except httpx.RequestError as exc:
            raise AppException(
                "The chatbot service is unavailable. Please try again later.",
                status_code=503,
            ) from exc

        try:
            data = response.json()
        except ValueError as exc:
            raise AppException(
                "The chatbot service returned an invalid response.",
                status_code=502,
            ) from exc

        if not isinstance(data, dict):
            raise AppException(
                "The chatbot service returned an invalid response.",
                status_code=502,
            )

        choices = data.get("choices")
        if not isinstance(choices, list) or not choices:
            raise AppException(
                "The chatbot service returned an invalid response.",
                status_code=502,
            )

        first_choice = choices[0]
        if not isinstance(first_choice, dict):
            raise AppException(
                "The chatbot service returned an invalid response.",
                status_code=502,
            )

        message_data = first_choice.get("message")
        if not isinstance(message_data, dict):
            raise AppException(
                "The chatbot service returned an invalid response.",
                status_code=502,
            )

        answer = message_data.get("content")
        if not isinstance(answer, str) or not answer.strip():
            raise AppException(
                "The chatbot service returned an empty response.",
                status_code=502,
            )

        return answer.strip()