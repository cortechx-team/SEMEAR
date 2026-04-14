from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import pandas as pd


INPUT_FILE = "silver_consolidada_pb.parquet"
OUTPUT_ENDERECOS = "lookup_enderecos_limpos.parquet"
OUTPUT_NOMES = "lookup_nomes_limpos.parquet"


def normalizar_texto(valor: object) -> str | None:
    if pd.isna(valor):
        return None

    texto = str(valor).strip().upper()

    if not texto:
        return None

    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r"[^A-Z0-9\s]", " ", texto)
    texto = re.sub(r"\s+", " ", texto).strip()

    return texto if texto else None


def padronizar_logradouro(valor: object) -> str | None:
    texto = normalizar_texto(valor)

    if not texto:
        return None

    substituicoes = {
        r"\bR\b": "RUA",
        r"\bRUA\b": "RUA",
        r"\bAV\b": "AVENIDA",
        r"\bAVEN\b": "AVENIDA",
        r"\bAVENIDA\b": "AVENIDA",
        r"\bAL\b": "ALAMEDA",
        r"\bTRAV\b": "TRAVESSA",
        r"\bTV\b": "TRAVESSA",
        r"\bROD\b": "RODOVIA",
        r"\bEST\b": "ESTRADA",
        r"\bPC\b": "PRACA",
        r"\bPCA\b": "PRACA",
        r"\bPRACA\b": "PRACA",
        r"\bLOT\b": "LOTEAMENTO",
        r"\bQD\b": "QUADRA",
        r"\bCJ\b": "CONJUNTO",
        r"\bRES\b": "RESIDENCIAL",
        r"\bCOND\b": "CONDOMINIO",
    }

    for padrao, substituicao in substituicoes.items():
        texto = re.sub(padrao, substituicao, texto)

    texto = re.sub(r"\s+", " ", texto).strip()
    return texto if texto else None


def main() -> None:
    caminho = Path(INPUT_FILE)

    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo nao encontrado: {INPUT_FILE}")

    df = pd.read_parquet(caminho)

    lookup_end = pd.DataFrame({
        "cnpj_base": df["cnpj_base"],
        "tipo_logradouro_limpo": df["tipo_logradouro"].apply(padronizar_logradouro),
        "logradouro_limpo": df["logradouro"].apply(padronizar_logradouro),
        "numero_limpo": df["numero"].apply(normalizar_texto),
        "complemento_limpo": df["complemento"].apply(normalizar_texto),
        "bairro_limpo": df["bairro"].apply(normalizar_texto),
        "cep_limpo": df["cep"].apply(normalizar_texto),
        "uf_limpo": df["uf"].apply(normalizar_texto),
        "nome_municipio_limpo": df["nome_municipio"].apply(normalizar_texto),
    })

    lookup_end = lookup_end.drop_duplicates()
    lookup_end.to_parquet(OUTPUT_ENDERECOS, index=False)

    lookup_nomes = pd.DataFrame({
        "cnpj_base": df["cnpj_base"],
        "nome_fantasia_limpo": df["nome_fantasia"].apply(normalizar_texto),
        "razao_social_limpo": df["razao_social"].apply(normalizar_texto),
    })

    lookup_nomes = lookup_nomes.drop_duplicates()
    lookup_nomes.to_parquet(OUTPUT_NOMES, index=False)

    print("Arquivos gerados com sucesso:")
    print(f"- {OUTPUT_ENDERECOS}")
    print(f"- {OUTPUT_NOMES}")


if __name__ == "__main__":
    main()