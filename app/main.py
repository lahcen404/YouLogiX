
from fastapi import FastAPI

from app.core.exceptions import AppException
from app.core.exception_handlers import app_exception_handler
from app.core.exceptions import NotFoundException

from app.core.logging import setup_logging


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
