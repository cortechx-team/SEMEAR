from fastapi import APIRouter

from app.models.schemas import FormInput, ValidationResponse
from app.services.validation import validate_form_input

router = APIRouter()


@router.post("/validate", response_model=ValidationResponse)
async def validate(payload: FormInput):
    return validate_form_input(payload)
