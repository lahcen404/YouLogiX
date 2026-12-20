
from collections.abc import Generator

from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.modules.chatbot.service import ChatbotService



def get_db() -> Generator[Session, None, None]:

    # provide a database session for each request


    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
        

def get_chatbot_service() -> ChatbotService:
     return ChatbotService()