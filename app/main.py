
from fastapi import FastAPI

from app.core.exceptions import AppException
from app.core.exception_handlers import app_exception_handler
from app.core.exceptions import NotFoundException
from app.core.logging import setup_logging
from app.modules.clients.router import router as clients_router
from app.modules.colis.router import (
    public_tracking_router,
    router as colis_router,
)
from app.modules.destinataires.router import router as destinataires_router
from app.modules.historique.router import router as historique_router
from app.modules.livreurs.router import router as livreurs_router
from app.modules.zones.router import router as zones_router
from app.modules.chatbot.router import router as chatbot_router
from app.modules.utilisateurs.router import router as auth_router

setup_logging()

app = FastAPI(
    title="YouLogiX API",
    description="Parcel Delivery Management System API",
    version="1.0.0",
)

app.add_exception_handler(
    AppException,
    app_exception_handler,
)

app.include_router(clients_router)
app.include_router(destinataires_router)
app.include_router(livreurs_router)
app.include_router(zones_router)
app.include_router(colis_router)
app.include_router(public_tracking_router)
app.include_router(historique_router)
app.include_router(chatbot_router)
app.include_router(auth_router)


@app.get("/test-error")
def test_error():
    raise NotFoundException("Parcel not found")


@app.get("/")
def root():
    return {
        "message": "Welcome to YouLogiX API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
