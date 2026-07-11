"""Calcula indicadores de PCP e exporta resultados analíticos."""
from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from typing import Any
import pandas as pd

try:
    from .config import DATABASE_PATH, OUTPUTS_DIR
except ImportError:
    from config import DATABASE_PATH, OUTPUTS_DIR


QUERIES = {
    "kpis_ordens": "SELECT * FROM vw_kpis_ordens",
    "backlog_por_centro": "SELECT * FROM vw_backlog_centro ORDER BY backlog_unidades DESC",
    "pareto_atrasos": "SELECT * FROM vw_pareto_atrasos ORDER BY horas_atraso DESC",
    "producao_mensal": "SELECT * FROM vw_producao_mensal ORDER BY mes",
    "materiais_criticos": "SELECT * FROM vw_materiais_criticos ORDER BY deficit_estoque DESC",
    "valor_estoque_familia": "SELECT * FROM vw_estoque_familia ORDER BY valor_estoque DESC",
    "carteira_aberta": "SELECT * FROM vw_carteira_aberta ORDER BY valor_carteira DESC",
    "otd_por_centro": "SELECT * FROM vw_otd_centro ORDER BY otd_percentual DESC",
}


def executar_consultas() -> dict[str, pd.DataFrame]:
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(f"Banco não encontrado: {DATABASE_PATH}. Execute etl.py primeiro.")

    with closing(sqlite3.connect(DATABASE_PATH)) as conn:
        resultados = {nome: pd.read_sql_query(sql, conn) for nome, sql in QUERIES.items()}

        resumo_estoque = pd.read_sql_query(
            """
            SELECT
                SUM(CASE WHEN estoque_atual < estoque_seguranca THEN 1 ELSE 0 END) AS materiais_abaixo_seguranca,
                ROUND(AVG(estoque_atual / NULLIF(consumo_medio_diario, 0)), 2) AS cobertura_media_dias,
                ROUND(SUM(estoque_atual * custo_unitario), 2) AS valor_total_estoque
            FROM materiais
            """,
            conn,
        )
        resumo_carteira = pd.read_sql_query(
            """
            SELECT
                COUNT(*) AS pedidos_em_aberto,
                ROUND(SUM(quantidade * valor_unitario), 2) AS valor_carteira_aberta
            FROM pedidos
            WHERE status IN ('aberto','parcial','atrasado')
            """,
            conn,
        )
        resumo_producao = pd.read_sql_query(
            """
            SELECT
                SUM(quantidade_planejada) AS producao_planejada_total,
                SUM(CASE WHEN status = 'concluida' THEN quantidade_realizada ELSE 0 END) AS producao_realizada_total
            FROM ordens_producao
            """,
            conn,
        )

    resultados["resumo_estoque"] = resumo_estoque
    resultados["resumo_carteira"] = resumo_carteira
    resultados["resumo_producao"] = resumo_producao
    return resultados


def construir_resumo(resultados: dict[str, pd.DataFrame]) -> dict[str, Any]:
    kpis = resultados["kpis_ordens"].iloc[0].to_dict()
    estoque = resultados["resumo_estoque"].iloc[0].to_dict()
    carteira = resultados["resumo_carteira"].iloc[0].to_dict()
    producao = resultados["resumo_producao"].iloc[0].to_dict()

    resumo = {**kpis, **estoque, **carteira, **producao}
    # Converte tipos NumPy para tipos serializáveis.
    return {chave: (valor.item() if hasattr(valor, "item") else valor) for chave, valor in resumo.items()}


def exportar_resultados(resultados: dict[str, pd.DataFrame], resumo: dict[str, Any]) -> None:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    for nome, df in resultados.items():
        df.to_csv(OUTPUTS_DIR / f"{nome}.csv", index=False, encoding="utf-8-sig")

    (OUTPUTS_DIR / "resumo_kpis.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def formatar_moeda(valor: float) -> str:
    texto = f"R$ {valor:,.2f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def main() -> None:
    resultados = executar_consultas()
    resumo = construir_resumo(resultados)
    exportar_resultados(resultados, resumo)

    print("Indicadores calculados:")
    print(f"- OTD: {resumo['otd_percentual']:.2f}%")
    print(f"- Lead time médio: {resumo['lead_time_medio_dias']:.2f} dias")
    print(f"- Ordens atrasadas em aberto: {int(resumo['ordens_atrasadas_abertas'])}")
    print(f"- Backlog: {int(resumo['backlog_total_unidades']):,} unidades")
    print(f"- Materiais abaixo do estoque de segurança: {int(resumo['materiais_abaixo_seguranca'])}")
    print(f"- Valor total do estoque: {formatar_moeda(float(resumo['valor_total_estoque']))}")
    print(f"- Carteira de pedidos em aberto: {formatar_moeda(float(resumo['valor_carteira_aberta']))}")
    print(f"Resultados exportados para: {OUTPUTS_DIR}")


if __name__ == "__main__":
    main()
