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
