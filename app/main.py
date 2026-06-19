from fastapi import FastAPI

from app.routers.health import router as health_router
from app.routers.predict import router as predict_router

app = FastAPI(title="SEMEAR Model API")

app.include_router(health_router)
app.include_router(predict_router)
