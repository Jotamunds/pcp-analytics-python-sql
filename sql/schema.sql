PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS apontamentos_atraso;
DROP TABLE IF EXISTS ordens_producao;
DROP TABLE IF EXISTS materiais;
DROP TABLE IF EXISTS pedidos;

CREATE TABLE ordens_producao (
    ordem_id TEXT PRIMARY KEY,
    produto_id TEXT NOT NULL,
    centro_trabalho TEXT NOT NULL,
    data_criacao DATE NOT NULL,
    data_planejada_inicio DATE NOT NULL,
    data_planejada_fim DATE NOT NULL,
    data_real_inicio DATE,
    data_real_fim DATE,
    quantidade_planejada INTEGER NOT NULL CHECK (quantidade_planejada >= 0),
    quantidade_realizada INTEGER NOT NULL CHECK (quantidade_realizada >= 0),
    status TEXT NOT NULL CHECK (status IN ('concluida','em_producao','atrasada','planejada'))
);

CREATE TABLE apontamentos_atraso (
    apontamento_id TEXT PRIMARY KEY,
    ordem_id TEXT NOT NULL,
    motivo_atraso TEXT NOT NULL,
    horas_atraso REAL NOT NULL CHECK (horas_atraso >= 0),
    data_apontamento DATE NOT NULL,
    observacao TEXT,
    FOREIGN KEY (ordem_id) REFERENCES ordens_producao(ordem_id)
);

CREATE TABLE materiais (
    material_id TEXT PRIMARY KEY,
    descricao TEXT NOT NULL,
    familia TEXT NOT NULL,
    unidade TEXT NOT NULL,
    estoque_atual REAL NOT NULL CHECK (estoque_atual >= 0),
    estoque_seguranca REAL NOT NULL CHECK (estoque_seguranca >= 0),
    consumo_medio_diario REAL NOT NULL CHECK (consumo_medio_diario >= 0),
    custo_unitario REAL NOT NULL CHECK (custo_unitario >= 0),
    lead_time_reposicao_dias INTEGER NOT NULL CHECK (lead_time_reposicao_dias >= 0),
    ultima_movimentacao DATE
);

CREATE TABLE pedidos (
    pedido_id TEXT PRIMARY KEY,
    cliente_id TEXT NOT NULL,
    cliente TEXT NOT NULL,
    produto_id TEXT NOT NULL,
    data_pedido DATE NOT NULL,
    data_prometida DATE NOT NULL,
    data_entrega DATE,
    quantidade INTEGER NOT NULL CHECK (quantidade >= 0),
    valor_unitario REAL NOT NULL CHECK (valor_unitario >= 0),
    status TEXT NOT NULL CHECK (status IN ('entregue','aberto','parcial','atrasado','cancelado'))
);

CREATE INDEX idx_ordens_status ON ordens_producao(status);
CREATE INDEX idx_ordens_centro ON ordens_producao(centro_trabalho);
CREATE INDEX idx_ordens_datas ON ordens_producao(data_planejada_fim, data_real_fim);
CREATE INDEX idx_atrasos_ordem ON apontamentos_atraso(ordem_id);
CREATE INDEX idx_materiais_familia ON materiais(familia);
CREATE INDEX idx_pedidos_status ON pedidos(status);
CREATE INDEX idx_pedidos_datas ON pedidos(data_pedido, data_prometida);
