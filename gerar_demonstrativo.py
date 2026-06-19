from __future__ import annotations

import pandas as pd
import matplotlib.pyplot as plt


RAW_FILE = "silver_consolidada_pb.parquet"
CLEAN_END_FILE = "lookup_enderecos_limpos.parquet"
CLEAN_NAMES_FILE = "lookup_nomes_limpos.parquet"


def normalizar_comparacao(serie: pd.Series) -> pd.Series:
    return serie.fillna("").astype(str).str.strip()


def main() -> None:
    df_raw = pd.read_parquet(RAW_FILE)
    df_end = pd.read_parquet(CLEAN_END_FILE)
    df_names = pd.read_parquet(CLEAN_NAMES_FILE)

    # Junta pelos IDs para garantir comparação correta
    base = df_raw[[
        "cnpj_base",
        "tipo_logradouro",
        "logradouro",
        "numero",
        "complemento",
        "bairro",
        "cep",
        "uf",
        "nome_municipio",
        "nome_fantasia",
        "razao_social",
    ]].merge(
        df_end,
        on="cnpj_base",
        how="left",
    ).merge(
        df_names,
        on="cnpj_base",
        how="left",
    )

    comparacoes = {
        "tipo_logradouro": ("tipo_logradouro", "tipo_logradouro_limpo"),
        "logradouro": ("logradouro", "logradouro_limpo"),
        "numero": ("numero", "numero_limpo"),
        "complemento": ("complemento", "complemento_limpo"),
        "bairro": ("bairro", "bairro_limpo"),
        "cep": ("cep", "cep_limpo"),
        "uf": ("uf", "uf_limpo"),
        "nome_municipio": ("nome_municipio", "nome_municipio_limpo"),
        "nome_fantasia": ("nome_fantasia", "nome_fantasia_limpo"),
        "razao_social": ("razao_social", "razao_social_limpo"),
    }

    resultados = []
    for nome, (col_raw, col_clean) in comparacoes.items():
        mudou = normalizar_comparacao(base[col_raw]) != normalizar_comparacao(base[col_clean])
        resultados.append({
            "coluna": nome,
            "qtd_alterados": int(mudou.sum()),
            "percentual_alterado": round(mudou.mean() * 100, 2),
        })

    df_resultados = pd.DataFrame(resultados).sort_values("qtd_alterados", ascending=False)

    # Grafico 1: quantidade alterada por coluna
    plt.figure(figsize=(10, 6))
    plt.bar(df_resultados["coluna"], df_resultados["qtd_alterados"])
    plt.xticks(rotation=45, ha="right")
    plt.ylabel("Quantidade de registros alterados")
    plt.title("Impacto da padronizacao por coluna")
    plt.tight_layout()
    plt.savefig("grafico_colunas_alteradas.png", dpi=150)
    plt.close()

    # Grafico 2: percentual alterado por coluna
    plt.figure(figsize=(10, 6))
    plt.bar(df_resultados["coluna"], df_resultados["percentual_alterado"])
    plt.xticks(rotation=45, ha="right")
    plt.ylabel("Percentual de registros alterados (%)")
    plt.title("Percentual de alteracao por coluna")
    plt.tight_layout()
    plt.savefig("grafico_percentual_alterado.png", dpi=150)
    plt.close()

    # CSV demonstrativo antes vs depois
    demo = base[[
        "cnpj_base",
        "tipo_logradouro", "tipo_logradouro_limpo",
        "logradouro", "logradouro_limpo",
        "bairro", "bairro_limpo",
        "nome_municipio", "nome_municipio_limpo",
        "nome_fantasia", "nome_fantasia_limpo",
        "razao_social", "razao_social_limpo",
    ]].head(100)

    demo.to_csv("demo_antes_depois.csv", index=False)
    df_resultados.to_csv("resumo_impacto_limpeza.csv", index=False)

    print("Arquivos gerados:")
    print("- grafico_colunas_alteradas.png")
    print("- grafico_percentual_alterado.png")
    print("- demo_antes_depois.csv")
    print("- resumo_impacto_limpeza.csv")


if __name__ == "__main__":
    main()