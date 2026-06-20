"""Validation helpers that check form input against CSV lookup datasets."""

import csv
from functools import lru_cache
from pathlib import Path

from app.models.schemas import FormInput, ValidationErrorDetail, ValidationResponse

# Path to the CSV data files served by the frontend
_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "frontend" / "public" / "data"


@lru_cache(maxsize=1)
def _load_municipios() -> set[str]:
    """Load valid municipality names from cidade-pib.csv."""
    path = _DATA_DIR / "cidade-pib.csv"
    result: set[str] = set()
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            nome = row.get("nome_municipio", "").strip()
            if nome:
                result.add(nome)
    return result


@lru_cache(maxsize=1)
def _load_ramos() -> set[str]:
    """Load valid ramo_atividade values from ramo-atividade.csv."""
    path = _DATA_DIR / "ramo-atividade.csv"
    result: set[str] = set()
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ramo = row.get("ramo_atividade", "").strip()
            if ramo:
                result.add(ramo)
    return result


@lru_cache(maxsize=1)
def _load_logradouros() -> set[str]:
    """Load valid tipo_logradouro values from logradouro.csv."""
    path = _DATA_DIR / "logradouro.csv"
    result: set[str] = set()
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            tipo = row.get("tipo_logradouro", "").strip()
            if tipo:
                result.add(tipo)
    return result


def validate_form_input(data: FormInput) -> ValidationResponse:
    """Validate form fields against the CSV lookup datasets."""
    errors: list[ValidationErrorDetail] = []

    municipios = _load_municipios()
    if data.nome_municipio not in municipios:
        errors.append(
            ValidationErrorDetail(
                field="nome_municipio",
                message=f"'{data.nome_municipio}' não é um município válido.",
            )
        )

    ramos = _load_ramos()
    if data.ramo_atividade not in ramos:
        errors.append(
            ValidationErrorDetail(
                field="ramo_atividade",
                message=f"'{data.ramo_atividade}' não é um ramo de atividade válido.",
            )
        )

    logradouros = _load_logradouros()
    if data.tipo_logradouro not in logradouros:
        errors.append(
            ValidationErrorDetail(
                field="tipo_logradouro",
                message=f"'{data.tipo_logradouro}' não é um tipo de logradouro válido.",
            )
        )

    return ValidationResponse(valid=len(errors) == 0, errors=errors)
