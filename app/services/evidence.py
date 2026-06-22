"""Post-prediction evidence adjustment using historical statistics.

Loads ``ramo_municipio_estatisticas.csv`` once at import time and exposes
:func:`adjust_confidence` which applies the Bayesian-style shrinkage
formula without touching the ML model itself.
"""

import csv
from functools import lru_cache
from pathlib import Path
from typing import TypedDict

_CSV_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "lookups" / "ramo-municipio-estatisticas.csv"

# Shrinkage constant – controls how quickly weight shifts from global to model.
_K = 10


class EvidenceResult(TypedDict):
    adjusted_probability: float
    historical_sample_count: int
    historical_success_rate: float | None
    evidence_level: str | None


class _LookupRow(TypedDict):
    qtd_empresas: int
    taxa_sucesso: float | None
    nivel_evidencia: str | None


@lru_cache(maxsize=1)
def _load_lookup() -> tuple[dict[tuple[str, str], _LookupRow], float]:
    """Load the CSV and compute P_global as a weighted average.

    Returns a tuple of (lookup_dict, p_global).
    """
    lookup: dict[tuple[str, str], _LookupRow] = {}
    weighted_sum = 0.0
    total_empresas = 0

    with open(_CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            municipio = row.get("nome_municipio", "").strip()
            ramo = row.get("ramo_atividade", "").strip()
            if not municipio or not ramo:
                continue

            qtd = int(row.get("qtd_empresas", "0") or "0")
            taxa_raw = row.get("taxa_sucesso", "").strip()
            taxa = float(taxa_raw) if taxa_raw else None
            nivel = row.get("nivel_evidencia", "").strip() or None

            lookup[(municipio, ramo)] = _LookupRow(
                qtd_empresas=qtd,
                taxa_sucesso=taxa,
                nivel_evidencia=nivel,
            )

            if taxa is not None and qtd > 0:
                weighted_sum += taxa * qtd
                total_empresas += qtd

    p_global = weighted_sum / total_empresas if total_empresas > 0 else 0.5
    return lookup, p_global


def adjust_confidence(
    p_model: float,
    nome_municipio: str,
    ramo_atividade: str,
) -> EvidenceResult:
    """Apply shrinkage adjustment to *p_model* based on historical evidence.

    Formula::

        weight = N / (N + K)
        P_adjusted = weight * P_model + (1 - weight) * P_global

    If the municipality/activity combination is missing, ``N = 0``.
    """
    lookup, p_global = _load_lookup()
    row = lookup.get((nome_municipio, ramo_atividade))

    if row is not None:
        n = row["qtd_empresas"]
        taxa_sucesso = row["taxa_sucesso"]
        nivel_evidencia = row["nivel_evidencia"]
    else:
        n = 0
        taxa_sucesso = None
        nivel_evidencia = None

    weight = n / (n + _K)
    adjusted = weight * p_model + (1 - weight) * p_global

    return EvidenceResult(
        adjusted_probability=adjusted,
        historical_sample_count=n,
        historical_success_rate=taxa_sucesso,
        evidence_level=nivel_evidencia,
    )
