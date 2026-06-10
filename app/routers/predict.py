from fastapi import APIRouter

from app.models.ml_model import chamar_modelo
from app.models.schemas import PredictRequest, PredicaoModelo

router = APIRouter()


@router.post("/predict", response_model=PredicaoModelo)
async def predict(payload: PredictRequest):
    return chamar_modelo(payload.input)
