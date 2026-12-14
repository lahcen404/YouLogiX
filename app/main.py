
from fastapi import FastAPI

app = FastAPI(
    title="YouLogiX API",
    description="Parcel Delivery Management System API",
    version="1.0.0",
)


@app.get("/")
def root():
    return {
        "message": "Welcome to YouLogiX API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
