from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel

MODEL_PATH = Path(__file__).with_name("model_pipeline.pkl")

app = FastAPI(title="SEMEAR Model API")
model = joblib.load(MODEL_PATH)

FEATURES = list(model.feature_names_in_)


class DadosModelo(BaseModel):
    robust__capital_social: float
    robust__pib_medio: float
    robust__idade_em_dias: float
    ordinal__porte_empresa: float
    target_robust__ramo_atividade: float
    target_robust__nome_municipio: float
    rare_target__tipo_logradouro_grouped: float


class PredicaoModelo(BaseModel):
    prediction: int
    is_active: bool
    probability: float | None = None


def chamar_modelo(dados: DadosModelo) -> PredicaoModelo:
    entrada = pd.DataFrame([dados.model_dump()])[FEATURES]
    prediction = int(model.predict(entrada)[0])
    probability = None

    if hasattr(model, "predict_proba"):
        class_index = list(model.classes_).index(prediction)
        probability = float(model.predict_proba(entrada)[0][class_index])

    return PredicaoModelo(
        prediction=prediction,
        is_active=bool(prediction),
        probability=probability,
    )


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/predict", response_model=PredicaoModelo)
async def predict(dados: DadosModelo):
    return chamar_modelo(dados)


@app.post("/endpoint", response_model=PredicaoModelo)
async def endpoint(dados: DadosModelo):
    return chamar_modelo(dados)


