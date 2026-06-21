from pydantic import BaseModel


class DadosModelo(BaseModel):
    robust__capital_social: float
    robust__pib_medio: float
    ordinal__porte_empresa: float
    target_robust__ramo_atividade: float
    target_robust__nome_municipio: float
    rare_target__tipo_logradouro_grouped: float


class PredictRequest(BaseModel):
    input: DadosModelo


class PredicaoModelo(BaseModel):
    prediction: int
    confidence: float | None = None
    prediction_probability: float | None = None
    adjusted_probability: float | None = None
    historical_sample_count: int = 0
    historical_success_rate: float | None = None
    evidence_level: str | None = None


class FormInput(BaseModel):
    ramo_atividade: str
    nome_municipio: str
    capital_social: float
    porte_empresa: str
    tipo_logradouro: str
    pib_medio: float
    bairro: str


class ValidationErrorDetail(BaseModel):
    field: str
    message: str


class ValidationResponse(BaseModel):
    valid: bool
    errors: list[ValidationErrorDetail] = []
