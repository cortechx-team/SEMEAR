import os
import sys

import joblib
import pandas as pd
from dotenv import load_dotenv
from huggingface_hub import hf_hub_download

# RareCategoryGrouper must be available in __main__ before loading the
# preprocessor because the pickle was serialized with the class in __main__.
from app.models.rare_category_grouper import RareCategoryGrouper
sys.modules["__main__"].RareCategoryGrouper = RareCategoryGrouper  # type: ignore[attr-defined]

from app.models.schemas import FormInput, PredicaoModelo  # noqa: E402

load_dotenv()

_HF_TOKEN = os.getenv("HF_TOKEN")
_REPO = "Cortechx/projeto-semear-pb"

MODEL_PATH = hf_hub_download(
    repo_id=_REPO,
    repo_type="dataset",
    filename="models/modelo_lightgbm.pkl",
    token=_HF_TOKEN,
)

PREPROCESSOR_PATH = hf_hub_download(
    repo_id=_REPO,
    repo_type="dataset",
    filename="models/preprocessor/preprocessor.joblib",
    token=_HF_TOKEN,
)

model = joblib.load(MODEL_PATH)
preprocessor = joblib.load(PREPROCESSOR_PATH)
MODEL_FEATURES = list(model.feature_names_in_)


def chamar_modelo(dados: FormInput) -> PredicaoModelo:
    """Receive raw form data, preprocess, and run the model prediction."""
    # Build the DataFrame expected by the preprocessor
    df = pd.DataFrame([{
        "capital_social": dados.capital_social,
        "pib_medio": dados.pib_medio,
        "idade_em_dias": 0,  # not used by the model, required by preprocessor
        "porte_empresa": dados.porte_empresa,
        "ramo_atividade": dados.ramo_atividade,
        "nome_municipio": dados.nome_municipio,
        "tipo_logradouro": dados.tipo_logradouro,
    }])

    # Transform through the saved preprocessor pipeline
    transformed = preprocessor.transform(df)
    feature_names = preprocessor.get_feature_names_out()
    df_features = pd.DataFrame(transformed, columns=feature_names)

    # Select only the features the model was trained on
    print(df_features)
    df_model = df_features[MODEL_FEATURES]

    prediction = int(model.predict(df_model)[0])
    confidence = None

    if hasattr(model, "predict_proba"):
        positive_class_index = list(model.classes_).index(1)
        confidence = float(model.predict_proba(df_model)[0][positive_class_index])

    return PredicaoModelo(prediction=prediction, confidence=confidence)
