from fastapi import APIRouter, HTTPException

from app.models.ml_model import chamar_modelo
from app.models.schemas import FormInput, PredicaoModelo
from app.services.validation import validate_form_input

router = APIRouter()


@router.post("/predict", response_model=PredicaoModelo)
async def predict(payload: FormInput):
    validation = validate_form_input(payload)
    if not validation.valid:
        detail = [{"field": e.field, "message": e.message} for e in validation.errors]
        raise HTTPException(status_code=422, detail=detail)
    return chamar_modelo(payload)
