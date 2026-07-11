"""Gera os gráficos do projeto a partir do banco SQLite."""
from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

try:
    from .config import DATABASE_PATH, IMAGES_DIR
except ImportError:
    from config import DATABASE_PATH, IMAGES_DIR


def salvar(fig: plt.Figure, nome: str) -> None:
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    for eixo in fig.axes:
        sns.despine(ax=eixo)
    fig.tight_layout()
    fig.savefig(IMAGES_DIR / nome, dpi=160, bbox_inches="tight")
    plt.close(fig)


def carregar_dados() -> dict[str, pd.DataFrame]:
    with closing(sqlite3.connect(DATABASE_PATH)) as conn:
        return {
            "backlog": pd.read_sql_query("SELECT * FROM vw_backlog_centro ORDER BY backlog_unidades", conn),
            "pareto": pd.read_sql_query("SELECT * FROM vw_pareto_atrasos ORDER BY horas_atraso DESC", conn),
            "producao": pd.read_sql_query("SELECT * FROM vw_producao_mensal ORDER BY mes", conn),
            "materiais": pd.read_sql_query("SELECT * FROM vw_materiais_criticos", conn),
            "estoque_familia": pd.read_sql_query("SELECT * FROM vw_estoque_familia ORDER BY valor_estoque", conn),
            "carteira": pd.read_sql_query("SELECT * FROM vw_carteira_aberta ORDER BY valor_carteira", conn),
            "otd": pd.read_sql_query("SELECT * FROM vw_otd_centro ORDER BY otd_percentual", conn),
            "lead_time": pd.read_sql_query(
                """
                SELECT centro_trabalho,
                       julianday(data_real_fim) - julianday(data_real_inicio) AS lead_time_dias
                FROM ordens_producao
                WHERE status = 'concluida'
                  AND data_real_inicio IS NOT NULL
                  AND data_real_fim IS NOT NULL
                """, conn),
        }


def grafico_backlog(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.barh(df["centro_trabalho"], df["backlog_unidades"])
    ax.set_title("Backlog por centro de trabalho")
    ax.set_xlabel("Unidades pendentes")
    ax.set_ylabel("Centro de trabalho")
    ax.bar_label(ax.containers[0], fmt="%.0f", padding=3)
    salvar(fig, "backlog_por_centro.png")


def grafico_pareto(df: pd.DataFrame) -> None:
    fig, ax1 = plt.subplots(figsize=(11, 6))
    x = range(len(df))
    ax1.bar(x, df["horas_atraso"])
    ax1.set_ylabel("Horas de atraso")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(df["motivo_atraso"], rotation=35, ha="right")
    ax1.set_title("Pareto dos motivos de atraso")

    ax2 = ax1.twinx()
    ax2.plot(x, df["percentual_acumulado"], marker="o")
    ax2.axhline(80, linestyle="--", linewidth=1)
    ax2.set_ylabel("Percentual acumulado (%)")
    ax2.set_ylim(0, 105)
    salvar(fig, "pareto_motivos_atraso.png")


def grafico_producao(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.plot(df["mes"], df["quantidade_planejada"], marker="o", label="Planejada")
    ax.plot(df["mes"], df["quantidade_realizada"], marker="o", label="Realizada")
    ax.set_title("Produção planejada versus realizada por mês")
    ax.set_xlabel("Mês")
    ax.set_ylabel("Quantidade")
    ax.tick_params(axis="x", rotation=45)
    ax.legend()
    salvar(fig, "producao_planejada_vs_realizada.png")


def grafico_materiais_criticos(df: pd.DataFrame) -> None:
    criticos = df[df["estoque_atual"] < df["estoque_seguranca"]].nlargest(15, "deficit_estoque").sort_values("deficit_estoque")
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.barh(criticos["material_id"], criticos["deficit_estoque"])
    ax.set_title("Top 15 materiais abaixo do estoque de segurança")
    ax.set_xlabel("Déficit de estoque")
    ax.set_ylabel("Material")
    ax.bar_label(ax.containers[0], fmt="%.1f", padding=3)
    salvar(fig, "materiais_criticos.png")


def grafico_cobertura(df: pd.DataFrame) -> None:
    cobertura = df["cobertura_dias"].replace([float("inf"), -float("inf")], pd.NA).dropna()
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.hist(cobertura, bins=18)
    ax.set_title("Distribuição da cobertura de estoque")
    ax.set_xlabel("Cobertura em dias")
    ax.set_ylabel("Quantidade de materiais")
    salvar(fig, "cobertura_estoque.png")


def grafico_valor_estoque(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.barh(df["familia"], df["valor_estoque"])
    ax.set_title("Valor financeiro do estoque por família")
    ax.set_xlabel("Valor do estoque (R$)")
    ax.set_ylabel("Família")
    salvar(fig, "valor_estoque_por_familia.png")


def grafico_carteira(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(df["status"], df["valor_carteira"])
    ax.set_title("Carteira de pedidos em aberto por status")
    ax.set_xlabel("Status")
    ax.set_ylabel("Valor da carteira (R$)")
    ax.bar_label(ax.containers[0], fmt="%.0f", padding=3)
    salvar(fig, "carteira_pedidos_aberta.png")


def grafico_otd(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.barh(df["centro_trabalho"], df["otd_percentual"])
    ax.set_title("OTD por centro de trabalho")
    ax.set_xlabel("Ordens concluídas no prazo (%)")
    ax.set_xlim(0, 100)
    ax.bar_label(ax.containers[0], fmt="%.1f%%", padding=3)
    salvar(fig, "otd_por_centro.png")


def grafico_lead_time(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(10, 5.5))
    centros = sorted(df["centro_trabalho"].dropna().unique())
    series = [df.loc[df["centro_trabalho"] == centro, "lead_time_dias"].dropna() for centro in centros]
    ax.boxplot(series, vert=False, tick_labels=centros)
    ax.set_title("Distribuição do lead time por centro de trabalho")
    ax.set_xlabel("Lead time em dias")
    ax.set_ylabel("Centro de trabalho")
    salvar(fig, "lead_time_por_centro.png")


def gerar_graficos() -> None:
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(f"Banco não encontrado: {DATABASE_PATH}. Execute etl.py primeiro.")

    dados = carregar_dados()
    grafico_backlog(dados["backlog"])
    grafico_pareto(dados["pareto"])
    grafico_producao(dados["producao"])
    grafico_materiais_criticos(dados["materiais"])
    grafico_cobertura(dados["materiais"])
    grafico_valor_estoque(dados["estoque_familia"])
    grafico_carteira(dados["carteira"])
    grafico_otd(dados["otd"])
    grafico_lead_time(dados["lead_time"])


def main() -> None:
    gerar_graficos()
    print(f"Gráficos gerados em: {IMAGES_DIR}")
    for caminho in sorted(IMAGES_DIR.glob("*.png")):
        print(f"- {caminho.name}")


if __name__ == "__main__":
    main()
