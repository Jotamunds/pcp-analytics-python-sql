# Modelo de dados

```mermaid
erDiagram
    ORDENS_PRODUCAO ||--o{ APONTAMENTOS_ATRASO : possui
    ORDENS_PRODUCAO {
        text ordem_id PK
        text produto_id
        text centro_trabalho
        date data_planejada_fim
        date data_real_fim
        integer quantidade_planejada
        integer quantidade_realizada
        text status
    }
    APONTAMENTOS_ATRASO {
        text apontamento_id PK
        text ordem_id FK
        text motivo_atraso
        real horas_atraso
        date data_apontamento
    }
    MATERIAIS {
        text material_id PK
        text familia
        real estoque_atual
        real estoque_seguranca
        real consumo_medio_diario
        real custo_unitario
    }
    PEDIDOS {
        text pedido_id PK
        text cliente_id
        text produto_id
        date data_prometida
        integer quantidade
        real valor_unitario
        text status
    }
```

## Regras dos indicadores

- **OTD:** ordens concluídas com `data_real_fim <= data_planejada_fim` divididas por todas as ordens concluídas.
- **Lead time:** diferença, em dias, entre início real e fim real das ordens concluídas.
- **Backlog:** quantidade planejada menos quantidade realizada para ordens não concluídas.
- **Cobertura:** estoque atual dividido pelo consumo médio diário.
- **Valor do estoque:** estoque atual multiplicado pelo custo unitário.
- **Carteira aberta:** valor dos pedidos com status `aberto`, `parcial` ou `atrasado`.
