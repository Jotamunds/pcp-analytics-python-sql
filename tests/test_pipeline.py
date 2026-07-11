import json
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path

import pandas as pd

from src.config import DATABASE_PATH, OUTPUTS_DIR, IMAGES_DIR
from src.gerar_dados import gerar_ordens, gerar_materiais
from src.indicadores import executar_consultas, construir_resumo
import numpy as np


class TestPCPAnalytics(unittest.TestCase):
    def test_geracao_deterministica(self):
        ordens_a = gerar_ordens(np.random.default_rng(42), n=20)
        ordens_b = gerar_ordens(np.random.default_rng(42), n=20)
        pd.testing.assert_frame_equal(ordens_a, ordens_b)

    def test_materiais_sem_valores_negativos(self):
        materiais = gerar_materiais(np.random.default_rng(42), n=30)
        colunas = ["estoque_atual", "estoque_seguranca", "consumo_medio_diario", "custo_unitario"]
        self.assertTrue((materiais[colunas] >= 0).all().all())

    def test_banco_e_views(self):
        self.assertTrue(DATABASE_PATH.exists())
        with closing(sqlite3.connect(DATABASE_PATH)) as conn:
            tabelas = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            views = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='view'")}
        self.assertTrue({"ordens_producao", "apontamentos_atraso", "materiais", "pedidos"}.issubset(tabelas))
        self.assertIn("vw_kpis_ordens", views)
        self.assertIn("vw_pareto_atrasos", views)

    def test_indicadores_em_faixas_validas(self):
        resumo = construir_resumo(executar_consultas())
        self.assertGreaterEqual(resumo["otd_percentual"], 0)
        self.assertLessEqual(resumo["otd_percentual"], 100)
        self.assertGreater(resumo["lead_time_medio_dias"], 0)
        self.assertGreaterEqual(resumo["backlog_total_unidades"], 0)
        self.assertGreater(resumo["valor_total_estoque"], 0)

    def test_artefatos_gerados(self):
        self.assertTrue((OUTPUTS_DIR / "resumo_kpis.json").exists())
        self.assertGreaterEqual(len(list(IMAGES_DIR.glob("*.png"))), 8)


if __name__ == "__main__":
    unittest.main()
