import pandas as pd
import logging
from pathlib import Path

# ==========================
# CONFIG
# ==========================
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_PATH = BASE_DIR / "data" / "silver" / "silver_consolidada_pb.parquet"
OUTPUT_PATH = BASE_DIR / "data" / "gold" / "lookup_target_idade.parquet"

COL_INICIO = "data_inicio_atividade"
COL_SITUACAO_DATA = "data_situacao_cadastral"
COL_SITUACAO = "situacao_cadastral"
COL_NOME = "razao_social"


# ==========================
# LOAD
# ==========================
def load_data(path: Path) -> pd.DataFrame:
    logger.info(f"Lendo: {path.name}")
    return pd.read_parquet(path)


# ==========================
# PROCESS
# ==========================
def process_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df[COL_INICIO] = pd.to_datetime(df[COL_INICIO], errors="coerce")
    df[COL_SITUACAO_DATA] = pd.to_datetime(df[COL_SITUACAO_DATA], errors="coerce")

    df[COL_SITUACAO] = df[COL_SITUACAO].astype(str).str.strip().str.zfill(2)

    hoje = pd.Timestamp.now()

    idade_baixada = (df[COL_SITUACAO_DATA] - df[COL_INICIO]).dt.days
    idade_ativa = (hoje - df[COL_INICIO]).dt.days

    df["idade_em_dias"] = idade_baixada.where(
        df[COL_SITUACAO] == "08",
        idade_ativa
    )

    df["is_active"] = df[COL_SITUACAO].map({"02": 1, "08": 0})

    df = df[
        (df["idade_em_dias"].notna()) &
        (df["idade_em_dias"] >= 0) &
        (df["is_active"].notna())
    ].copy()

    df["idade_em_dias"] = df["idade_em_dias"].astype("int32")
    df["is_active"] = df["is_active"].astype("int8")

    return df


# ==========================
# FORMATADOR DE TEXTO
# ==========================
def truncate(text, max_len=40):
    """Evita quebra de layout no terminal"""
    text = str(text)
    return text if len(text) <= max_len else text[:max_len] + "..."


# ==========================
# REPORT
# ==========================
def display_report(df: pd.DataFrame):
    print("\n" + "=" * 70)
    print("RELATÓRIO EXECUTIVO - TARGET")
    print("=" * 70)

    counts = df["is_active"].value_counts()
    percents = df["is_active"].value_counts(normalize=True) * 100

    print(f"Ativas   : {counts.get(1, 0):>8} ({percents.get(1, 0):.1f}%)")
    print(f"Baixadas : {counts.get(0, 0):>8} ({percents.get(0, 0):.1f}%)")

    print("-" * 70)
    print("TOP 5 EMPRESAS MAIS ANTIGAS")
    print("-" * 70)

    top_5 = df.sort_values("idade_em_dias", ascending=False).head(5).copy()

    # Trunca nome para não quebrar layout
    if COL_NOME in top_5.columns:
        top_5[COL_NOME] = top_5[COL_NOME].apply(truncate)

    cols = ["cnpj_base", COL_NOME, "idade_em_dias", "is_active"]

    print(
        top_5[cols].to_string(
            index=False,
            col_space=12,
            justify="left"
        )
    )

    print("-" * 70)
    print(f"Idade média: {df['idade_em_dias'].mean():.0f} dias")
    print("=" * 70 + "\n")


# ==========================
# SAVE
# ==========================
def save_data(df: pd.DataFrame, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)

    cols = ["cnpj_base", "idade_em_dias", "is_active"]
    if COL_NOME in df.columns:
        cols.insert(1, COL_NOME)

    df[cols].to_parquet(path, index=False)
    logger.info(f"Arquivo salvo em: {path}")


# ==========================
# MAIN
# ==========================
def main():
    df = load_data(INPUT_PATH)
    df = process_data(df)

    display_report(df)
    save_data(df, OUTPUT_PATH)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.exception(f"Erro no pipeline: {e}")