"""Executa todo o pipeline do projeto."""
from __future__ import annotations

try:
    from .gerar_dados import main as gerar_dados
    from .etl import executar_etl
    from .indicadores import executar_consultas, construir_resumo, exportar_resultados
    from .visualizacoes import gerar_graficos
except ImportError:
    from gerar_dados import main as gerar_dados
    from etl import executar_etl
    from indicadores import executar_consultas, construir_resumo, exportar_resultados
    from visualizacoes import gerar_graficos


def main() -> None:
    print("[1/4] Gerando dados fictícios...")
    gerar_dados()
    print("[2/4] Executando ETL e carga no SQLite...")
    executar_etl()
    print("[3/4] Calculando indicadores...")
    resultados = executar_consultas()
    resumo = construir_resumo(resultados)
    exportar_resultados(resultados, resumo)
    print("[4/4] Gerando visualizações...")
    gerar_graficos()
    print("Pipeline concluído com sucesso.")


if __name__ == "__main__":
    main()
