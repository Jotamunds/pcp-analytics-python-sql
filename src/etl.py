"""Executa validação, limpeza e carga dos CSVs no SQLite."""
from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
import pandas as pd

try:
    from .config import RAW_DIR, PROCESSED_DIR, DATABASE_PATH, DATABASE_DIR, SQL_DIR, REQUIRED_COLUMNS
except ImportError:
    from config import RAW_DIR, PROCESSED_DIR, DATABASE_PATH, DATABASE_DIR, SQL_DIR, REQUIRED_COLUMNS

DATE_COLUMNS = {
    "ordens_producao": ["data_criacao", "data_planejada_inicio", "data_planejada_fim", "data_real_inicio", "data_real_fim"],
    "apontamentos_atraso": ["data_apontamento"],
    "materiais": ["ultima_movimentacao"],
    "pedidos": ["data_pedido", "data_prometida", "data_entrega"],
}

NUMERIC_COLUMNS = {
    "ordens_producao": ["quantidade_planejada", "quantidade_realizada"],
    "apontamentos_atraso": ["horas_atraso"],
    "materiais": ["estoque_atual", "estoque_seguranca", "consumo_medio_diario", "custo_unitario", "lead_time_reposicao_dias"],
    "pedidos": ["quantidade", "valor_unitario"],
}

PRIMARY_KEYS = {
    "ordens_producao": "ordem_id",
    "apontamentos_atraso": "apontamento_id",
    "materiais": "material_id",
    "pedidos": "pedido_id",
}


def carregar_csv(nome: str) -> pd.DataFrame:
    caminho = RAW_DIR / f"{nome}.csv"
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}. Execute gerar_dados.py primeiro.")
    return pd.read_csv(caminho, encoding="utf-8-sig")


def validar_e_tratar(nome: str, df: pd.DataFrame) -> pd.DataFrame:
    faltantes = REQUIRED_COLUMNS[nome] - set(df.columns)
    if faltantes:
        raise ValueError(f"{nome}: colunas obrigatórias ausentes: {sorted(faltantes)}")

    df = df.copy()
    df.columns = [col.strip().lower() for col in df.columns]

    for coluna in DATE_COLUMNS[nome]:
        df[coluna] = pd.to_datetime(df[coluna], errors="coerce")

    for coluna in NUMERIC_COLUMNS[nome]:
        df[coluna] = pd.to_numeric(df[coluna], errors="coerce")

    chave = PRIMARY_KEYS[nome]
    if df[chave].isna().any():
        raise ValueError(f"{nome}: a chave {chave} possui valores nulos.")
    if df[chave].duplicated().any():
        duplicadas = df.loc[df[chave].duplicated(), chave].head().tolist()
        raise ValueError(f"{nome}: chaves duplicadas encontradas: {duplicadas}")

    # Remove espaços extras em campos textuais.
    for coluna in df.select_dtypes(include="object").columns:
        df[coluna] = df[coluna].str.strip()

    # Regras de consistência simples.
    for coluna in NUMERIC_COLUMNS[nome]:
        if df[coluna].isna().any():
            raise ValueError(f"{nome}: a coluna numérica {coluna} possui valores inválidos.")
        if (df[coluna] < 0).any():
            raise ValueError(f"{nome}: a coluna {coluna} possui valores negativos.")

    if nome == "ordens_producao":
        concluidas_sem_fim = (df["status"] == "concluida") & df["data_real_fim"].isna()
        if concluidas_sem_fim.any():
            raise ValueError("ordens_producao: existem ordens concluídas sem data_real_fim.")
    if nome == "pedidos":
        entregues_sem_data = (df["status"] == "entregue") & df["data_entrega"].isna()
        if entregues_sem_data.any():
            raise ValueError("pedidos: existem pedidos entregues sem data_entrega.")

    return df


def salvar_processado(nome: str, df: pd.DataFrame) -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED_DIR / f"{nome}.csv", index=False, date_format="%Y-%m-%d", encoding="utf-8-sig")


def preparar_para_sqlite(df: pd.DataFrame) -> pd.DataFrame:
    resultado = df.copy()
    for coluna in resultado.select_dtypes(include=["datetime64[ns]"]).columns:
        resultado[coluna] = resultado[coluna].dt.strftime("%Y-%m-%d")
    return resultado


def executar_script_sql(conexao: sqlite3.Connection, arquivo: Path) -> None:
    conexao.executescript(arquivo.read_text(encoding="utf-8"))


def executar_etl() -> dict[str, pd.DataFrame]:
    tabelas = {}
    for nome in REQUIRED_COLUMNS:
        df = validar_e_tratar(nome, carregar_csv(nome))
        salvar_processado(nome, df)
        tabelas[nome] = df

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    if DATABASE_PATH.exists():
        DATABASE_PATH.unlink()

    with closing(sqlite3.connect(DATABASE_PATH)) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        executar_script_sql(conn, SQL_DIR / "schema.sql")

        # A ordem garante que a tabela pai seja carregada antes da tabela filha.
        for nome in ["ordens_producao", "apontamentos_atraso", "materiais", "pedidos"]:
            preparar_para_sqlite(tabelas[nome]).to_sql(nome, conn, if_exists="append", index=False)

        executar_script_sql(conn, SQL_DIR / "views.sql")
        conn.commit()

        # Verificação de contagem após a carga.
        for nome, df in tabelas.items():
            qtd_banco = conn.execute(f"SELECT COUNT(*) FROM {nome}").fetchone()[0]
            if qtd_banco != len(df):
                raise RuntimeError(f"Falha de reconciliação em {nome}: CSV={len(df)}, SQLite={qtd_banco}")

    return tabelas


def main() -> None:
    tabelas = executar_etl()
    print(f"ETL concluído. Banco criado em: {DATABASE_PATH}")
    for nome, df in tabelas.items():
        print(f"- {nome}: {len(df):,} linhas validadas e carregadas")


if __name__ == "__main__":
    main()
