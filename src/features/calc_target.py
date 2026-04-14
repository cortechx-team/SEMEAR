import pandas as pd
import logging
from pathlib import Path

# --- CONFIGURAÇÃO DE LOGS E CAMINHOS ---
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
logger = logging.getLogger(__name__)

# Define as pastas do projeto
BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_PATH = BASE_DIR / "data" / "silver" / "silver_consolidada_pb.parquet"
OUTPUT_PATH = BASE_DIR / "data" / "gold" / "lookup_target_idade.parquet"

def load_data(path: Path) -> pd.DataFrame:
    """Lê o arquivo da camada Silver."""
    logger.info(f"Lendo: {path.name}")
    return pd.read_parquet(path)

def process_data(df: pd.DataFrame) -> pd.DataFrame:
    """Transforma os dados brutos em variáveis para o modelo."""
    df = df.copy()

    # Converte colunas para formato de data
    df["data_inicio_atividade"] = pd.to_datetime(df["data_inicio_atividade"], errors="coerce")
    df["data_situacao_cadastral"] = pd.to_datetime(df["data_situacao_cadastral"], errors="coerce")

    # Calcula a diferença de dias entre as datas
    df["idade_em_dias"] = (df["data_situacao_cadastral"] - df["data_inicio_atividade"]).dt.days

    # Padroniza o código da situação (ex: '2' vira '02')
    df["situacao_cadastral"] = df["situacao_cadastral"].astype(str).str.strip().str.zfill(2)

    # Mapeia o Target: 02 (Ativa) é 1, 08 (Baixada) é 0
    df["is_active"] = df["situacao_cadastral"].map({"02": 1, "08": 0})

    # Remove idades negativas e status desconhecidos
    df_clean = df[
        (df["idade_em_dias"] >= 0) & 
        (df["is_active"].notna())
    ].copy()

    # Otimiza os tipos para reduzir o tamanho do arquivo
    df_clean["is_active"] = df_clean["is_active"].astype("int8")
    df_clean["idade_em_dias"] = df_clean["idade_em_dias"].astype("int32")
    
    # Seleciona apenas as colunas solicitadas na issue
    return df_clean[["cnpj_base", "idade_em_dias", "is_active"]]

def display_report(df: pd.DataFrame):
    """Exibe o relatório detalhado para a reunião."""
    print("\n" + "="*50)
    print("RELATÓRIO EXECUTIVO - VARIÁVEL TARGET")
    print("="*50)

    # Cálculos de volume e porcentagem
    counts = df["is_active"].value_counts()
    percents = df["is_active"].value_counts(normalize=True) * 100

    print(f"Empresas Ativas (1):  {counts.get(1, 0)} ({percents.get(1, 0):.1f}%)")
    print(f"Empresas Baixadas (0): {counts.get(0, 0)} ({percents.get(0, 0):.1f}%)")
    
    print("-" * 50)
    print("TOP 5 EMPRESAS (MAIOR TEMPO DE VIDA):")
    # Mostra CNPJ, Idade e Status das 5 mais antigas
    top_5 = df.sort_values(by="idade_em_dias", ascending=False).head(5)
    print(top_5.to_string(index=False))
    
    print("-" * 50)
    print(f"Idade média geral: {df['idade_em_dias'].mean():.0f} dias")
    print("="*50 + "\n")

def save_data(df: pd.DataFrame, path: Path):
    """Salva o resultado final na camada Gold."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)
    logger.info(f"Arquivo salvo em: {path}")

# --- EXECUÇÃO DO PIPELINE ---
if __name__ == "__main__":
    try:
        # 1. Carrega os dados
        df_raw = load_data(INPUT_PATH)
        
        # 2. Processa e limpa
        df_final = process_data(df_raw)
        
        # 3. Mostra resultados no terminal
        display_report(df_final)
        
        # 4. Salva o arquivo final
        save_data(df_final, OUTPUT_PATH)
        
    except Exception as e:
        logger.error(f"Erro no pipeline: {e}")