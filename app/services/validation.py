"""Validation helpers that check form input against CSV lookup datasets."""

import csv
from functools import lru_cache
from pathlib import Path

from app.models.schemas import FormInput, ValidationErrorDetail, ValidationResponse

# Path to the canonical lookup CSV files
_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "lookups"


@lru_cache(maxsize=1)
def _load_municipios() -> set[str]:
    """Load valid municipality names from cidade-pib.csv."""
    path = _DATA_DIR / "cidade-pib.csv"
    result: set[str] = set()
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            nome = row.get("nome_municipio", "").strip().upper()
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
            tipo = row.get("tipo_logradouro", "").strip().upper()
            if tipo:
                result.add(tipo)
    return result


@lru_cache(maxsize=1)
def _load_municipio_bairros() -> dict[str, set[str]]:
    """Load valid (nome_municipio, bairro) pairs from cidade-bairros-revisado.csv or fallback to original."""
    path = _DATA_DIR / "cidade-bairros-revisado.csv"
    if not path.exists():
        path = _DATA_DIR / "cidade-bairros.csv"
        
    result: dict[str, set[str]] = {}
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            municipio = row.get("nome_municipio", "").strip().upper()
            bairro = row.get("bairro", "").strip().upper()
            if municipio and bairro:
                result.setdefault(municipio, set()).add(bairro)
    return result


def validate_form_input(data: FormInput) -> ValidationResponse:
    """Validate form fields against the CSV lookup datasets."""
    # Normalize inputs consistently
    data.nome_municipio = data.nome_municipio.strip().upper()
    data.tipo_logradouro = data.tipo_logradouro.strip().upper()
    data.bairro = data.bairro.strip().upper()
    data.ramo_atividade = data.ramo_atividade.strip()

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

    # Validate bairro together with nome_municipio.
    # "INDEFINIDO" is always valid for any municipality.
    if data.bairro != "INDEFINIDO":
        municipio_bairros = _load_municipio_bairros()
        bairros_validos = municipio_bairros.get(data.nome_municipio, set())
        if data.bairro not in bairros_validos:
            errors.append(
                ValidationErrorDetail(
                    field="bairro",
                    message=f"'{data.bairro}' não é um bairro válido para o município '{data.nome_municipio}'.",
                )
            )

    return ValidationResponse(valid=len(errors) == 0, errors=errors)
