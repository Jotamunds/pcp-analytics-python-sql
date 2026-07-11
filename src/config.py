from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DATABASE_DIR = PROJECT_ROOT / "database"
DATABASE_PATH = DATABASE_DIR / "pcp.db"
SQL_DIR = PROJECT_ROOT / "sql"
IMAGES_DIR = PROJECT_ROOT / "images"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"

REFERENCE_DATE = "2026-06-30"
RANDOM_SEED = 42

REQUIRED_COLUMNS = {
    "ordens_producao": {
        "ordem_id", "produto_id", "centro_trabalho", "data_criacao",
        "data_planejada_inicio", "data_planejada_fim", "data_real_inicio",
        "data_real_fim", "quantidade_planejada", "quantidade_realizada", "status"
    },
    "apontamentos_atraso": {
        "apontamento_id", "ordem_id", "motivo_atraso", "horas_atraso",
        "data_apontamento", "observacao"
    },
    "materiais": {
        "material_id", "descricao", "familia", "unidade", "estoque_atual",
        "estoque_seguranca", "consumo_medio_diario", "custo_unitario",
        "lead_time_reposicao_dias", "ultima_movimentacao"
    },
    "pedidos": {
        "pedido_id", "cliente_id", "cliente", "produto_id", "data_pedido",
        "data_prometida", "data_entrega", "quantidade", "valor_unitario", "status"
    },
}
