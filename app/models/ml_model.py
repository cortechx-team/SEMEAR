import os

import joblib
import pandas as pd
from dotenv import load_dotenv
from huggingface_hub import hf_hub_download

from app.models.schemas import DadosModelo, PredicaoModelo

load_dotenv()

MODEL_PATH = hf_hub_download(
    repo_id="Cortechx/projeto-semear-pb",
    repo_type="dataset",
    filename="models/modelo_lightgbm.pkl",
    token=os.getenv("HF_TOKEN"),
)

model = joblib.load(MODEL_PATH)
FEATURES = list(model.feature_names_in_)


def chamar_modelo(dados: DadosModelo) -> PredicaoModelo:
    entrada = pd.DataFrame([dados.model_dump()])[FEATURES]
    prediction = int(model.predict(entrada)[0])
    confidence = None

    if hasattr(model, "predict_proba"):
        class_index = list(model.classes_).index(prediction)
        confidence = float(model.predict_proba(entrada)[0][class_index])

    return PredicaoModelo(prediction=prediction, confidence=confidence)
