# Dicionário de dados

## ordens_producao

| Campo | Tipo | Descrição |
|---|---|---|
| ordem_id | texto | Identificador único da ordem |
| produto_id | texto | Código do produto produzido |
| centro_trabalho | texto | Recurso ou área produtiva |
| data_criacao | data | Data de criação da ordem |
| data_planejada_inicio | data | Início planejado |
| data_planejada_fim | data | Término planejado |
| data_real_inicio | data | Início efetivo |
| data_real_fim | data | Término efetivo |
| quantidade_planejada | inteiro | Quantidade programada |
| quantidade_realizada | inteiro | Quantidade apontada |
| status | texto | concluida, em_producao, atrasada ou planejada |

## apontamentos_atraso

| Campo | Tipo | Descrição |
|---|---|---|
| apontamento_id | texto | Identificador do apontamento |
| ordem_id | texto | Ordem relacionada |
| motivo_atraso | texto | Categoria da causa |
| horas_atraso | real | Impacto estimado em horas |
| data_apontamento | data | Data do registro |
| observacao | texto | Descrição resumida |

## materiais

| Campo | Tipo | Descrição |
|---|---|---|
| material_id | texto | Código do material |
| descricao | texto | Descrição fictícia |
| familia | texto | Família de compras/estoque |
| unidade | texto | Unidade de medida |
| estoque_atual | real | Saldo atual |
| estoque_seguranca | real | Limite mínimo de proteção |
| consumo_medio_diario | real | Demanda média diária |
| custo_unitario | real | Custo médio unitário |
| lead_time_reposicao_dias | inteiro | Prazo esperado de reposição |
| ultima_movimentacao | data | Última movimentação registrada |

## pedidos

| Campo | Tipo | Descrição |
|---|---|---|
| pedido_id | texto | Identificador do pedido |
| cliente_id | texto | Código fictício do cliente |
| cliente | texto | Nome fictício do cliente |
| produto_id | texto | Produto solicitado |
| data_pedido | data | Entrada do pedido |
| data_prometida | data | Data acordada de entrega |
| data_entrega | data | Data efetiva, quando entregue |
| quantidade | inteiro | Quantidade solicitada |
| valor_unitario | real | Preço unitário fictício |
| status | texto | entregue, aberto, parcial, atrasado ou cancelado |
