DROP VIEW IF EXISTS vw_kpis_ordens;
DROP VIEW IF EXISTS vw_backlog_centro;
DROP VIEW IF EXISTS vw_pareto_atrasos;
DROP VIEW IF EXISTS vw_producao_mensal;
DROP VIEW IF EXISTS vw_materiais_criticos;
DROP VIEW IF EXISTS vw_estoque_familia;
DROP VIEW IF EXISTS vw_carteira_aberta;
DROP VIEW IF EXISTS vw_otd_centro;

CREATE VIEW vw_kpis_ordens AS
SELECT
    ROUND(
        100.0 * SUM(CASE WHEN status = 'concluida' AND data_real_fim <= data_planejada_fim THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN status = 'concluida' THEN 1 ELSE 0 END), 0),
        2
    ) AS otd_percentual,
    ROUND(AVG(CASE
        WHEN status = 'concluida' AND data_real_inicio IS NOT NULL AND data_real_fim IS NOT NULL
        THEN julianday(data_real_fim) - julianday(data_real_inicio)
    END), 2) AS lead_time_medio_dias,
    SUM(CASE WHEN status = 'atrasada' THEN 1 ELSE 0 END) AS ordens_atrasadas_abertas,
    SUM(CASE WHEN status IN ('em_producao','atrasada','planejada')
        THEN MAX(quantidade_planejada - quantidade_realizada, 0) ELSE 0 END) AS backlog_total_unidades
FROM ordens_producao;

CREATE VIEW vw_backlog_centro AS
SELECT
    centro_trabalho,
    COUNT(*) AS ordens_abertas,
    SUM(MAX(quantidade_planejada - quantidade_realizada, 0)) AS backlog_unidades
FROM ordens_producao
WHERE status IN ('em_producao','atrasada','planejada')
GROUP BY centro_trabalho;

CREATE VIEW vw_pareto_atrasos AS
WITH motivos AS (
    SELECT
        motivo_atraso,
        COUNT(*) AS ocorrencias,
        ROUND(SUM(horas_atraso), 1) AS horas_atraso
    FROM apontamentos_atraso
    GROUP BY motivo_atraso
), acumulado AS (
    SELECT
        motivo_atraso,
        ocorrencias,
        horas_atraso,
        SUM(horas_atraso) OVER (ORDER BY horas_atraso DESC) AS horas_acumuladas,
        SUM(horas_atraso) OVER () AS horas_totais
    FROM motivos
)
SELECT
    motivo_atraso,
    ocorrencias,
    horas_atraso,
    ROUND(100.0 * horas_acumuladas / NULLIF(horas_totais, 0), 2) AS percentual_acumulado
FROM acumulado;

CREATE VIEW vw_producao_mensal AS
SELECT
    strftime('%Y-%m', data_planejada_fim) AS mes,
    SUM(quantidade_planejada) AS quantidade_planejada,
    SUM(CASE WHEN status = 'concluida' THEN quantidade_realizada ELSE 0 END) AS quantidade_realizada
FROM ordens_producao
GROUP BY strftime('%Y-%m', data_planejada_fim);

CREATE VIEW vw_materiais_criticos AS
SELECT
    material_id,
    descricao,
    familia,
    unidade,
    estoque_atual,
    estoque_seguranca,
    ROUND(estoque_seguranca - estoque_atual, 2) AS deficit_estoque,
    ROUND(estoque_atual / NULLIF(consumo_medio_diario, 0), 2) AS cobertura_dias,
    lead_time_reposicao_dias,
    CASE
        WHEN estoque_atual < estoque_seguranca THEN 'Abaixo do estoque de segurança'
        WHEN estoque_atual / NULLIF(consumo_medio_diario, 0) < lead_time_reposicao_dias THEN 'Risco durante o lead time'
        ELSE 'Adequado'
    END AS classificacao_risco
FROM materiais;

CREATE VIEW vw_estoque_familia AS
SELECT
    familia,
    COUNT(*) AS quantidade_materiais,
    ROUND(SUM(estoque_atual * custo_unitario), 2) AS valor_estoque
FROM materiais
GROUP BY familia;

CREATE VIEW vw_carteira_aberta AS
SELECT
    status,
    COUNT(*) AS quantidade_pedidos,
    SUM(quantidade) AS quantidade_itens,
    ROUND(SUM(quantidade * valor_unitario), 2) AS valor_carteira
FROM pedidos
WHERE status IN ('aberto','parcial','atrasado')
GROUP BY status;

CREATE VIEW vw_otd_centro AS
SELECT
    centro_trabalho,
    COUNT(*) AS ordens_concluidas,
    SUM(CASE WHEN data_real_fim <= data_planejada_fim THEN 1 ELSE 0 END) AS ordens_no_prazo,
    ROUND(100.0 * SUM(CASE WHEN data_real_fim <= data_planejada_fim THEN 1 ELSE 0 END) / COUNT(*), 2) AS otd_percentual
FROM ordens_producao
WHERE status = 'concluida'
GROUP BY centro_trabalho;
