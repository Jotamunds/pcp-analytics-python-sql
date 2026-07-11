-- 1) SELECT + WHERE + GROUP BY + ORDER BY
SELECT
    centro_trabalho,
    COUNT(*) AS ordens_atrasadas
FROM ordens_producao
WHERE status = 'atrasada'
GROUP BY centro_trabalho
ORDER BY ordens_atrasadas DESC;

-- 2) JOIN: ordens com seus motivos de atraso
SELECT
    op.ordem_id,
    op.centro_trabalho,
    op.data_planejada_fim,
    aa.motivo_atraso,
    aa.horas_atraso
FROM ordens_producao AS op
INNER JOIN apontamentos_atraso AS aa
    ON aa.ordem_id = op.ordem_id
ORDER BY aa.horas_atraso DESC
LIMIT 20;

-- 3) CASE WHEN: classificar cumprimento do prazo
SELECT
    ordem_id,
    centro_trabalho,
    status,
    CASE
        WHEN status = 'concluida' AND data_real_fim <= data_planejada_fim THEN 'No prazo'
        WHEN status = 'concluida' AND data_real_fim > data_planejada_fim THEN 'Concluída com atraso'
        WHEN status = 'atrasada' THEN 'Atrasada em aberto'
        ELSE 'Sem conclusão'
    END AS classificacao_prazo
FROM ordens_producao;

-- 4) CTE: backlog por centro acima da média
WITH backlog AS (
    SELECT
        centro_trabalho,
        SUM(MAX(quantidade_planejada - quantidade_realizada, 0)) AS backlog_unidades
    FROM ordens_producao
    WHERE status IN ('em_producao','atrasada','planejada')
    GROUP BY centro_trabalho
), media_backlog AS (
    SELECT AVG(backlog_unidades) AS media FROM backlog
)
SELECT
    b.centro_trabalho,
    b.backlog_unidades,
    ROUND(m.media, 2) AS media_backlog
FROM backlog AS b
CROSS JOIN media_backlog AS m
WHERE b.backlog_unidades > m.media
ORDER BY b.backlog_unidades DESC;

-- 5) Função de janela: Pareto com percentual acumulado
WITH motivos AS (
    SELECT motivo_atraso, SUM(horas_atraso) AS horas_atraso
    FROM apontamentos_atraso
    GROUP BY motivo_atraso
)
SELECT
    motivo_atraso,
    ROUND(horas_atraso, 1) AS horas_atraso,
    ROUND(
        100.0 * SUM(horas_atraso) OVER (ORDER BY horas_atraso DESC)
        / SUM(horas_atraso) OVER (),
        2
    ) AS percentual_acumulado
FROM motivos
ORDER BY horas_atraso DESC;

-- 6) Função de janela: ranking de valor de estoque por família
SELECT
    familia,
    ROUND(SUM(estoque_atual * custo_unitario), 2) AS valor_estoque,
    DENSE_RANK() OVER (ORDER BY SUM(estoque_atual * custo_unitario) DESC) AS ranking
FROM materiais
GROUP BY familia;

-- 7) View: consulta simplificada de materiais críticos
SELECT *
FROM vw_materiais_criticos
WHERE classificacao_risco <> 'Adequado'
ORDER BY deficit_estoque DESC;

-- 8) Carteira de pedidos em aberto
SELECT
    cliente,
    COUNT(*) AS pedidos_abertos,
    ROUND(SUM(quantidade * valor_unitario), 2) AS valor_carteira
FROM pedidos
WHERE status IN ('aberto','parcial','atrasado')
GROUP BY cliente
ORDER BY valor_carteira DESC
LIMIT 15;
