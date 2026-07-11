# PCP Analytics com Python e SQL

Projeto de análise de dados industriais que simula um fluxo completo de **PCP — Planejamento e Controle da Produção**: geração de bases, limpeza com Pandas, modelagem em SQLite, consultas SQL, cálculo de KPIs e visualização dos resultados.

> Os dados são totalmente fictícios e foram gerados apenas para fins de estudo e portfólio.

## Resultados da execução incluída

| Indicador | Resultado |
|---|---:|
| OTD — ordens concluídas no prazo | **65,36%** |
| Lead time médio | **7,41 dias** |
| Ordens atrasadas em aberto | **76** |
| Backlog total | **64.682 unidades** |
| Materiais abaixo do estoque de segurança | **65** |
| Cobertura média do estoque | **13,80 dias** |
| Valor financeiro do estoque | **R$ 929.929,19** |
| Carteira de pedidos em aberto | **R$ 3.005.209,95** |

## Visualizações

### Produção planejada versus realizada
![Produção planejada versus realizada](images/producao_planejada_vs_realizada.png)

### Pareto dos motivos de atraso
![Pareto dos motivos de atraso](images/pareto_motivos_atraso.png)

### Backlog por centro de trabalho
![Backlog por centro de trabalho](images/backlog_por_centro.png)

### Materiais críticos
![Materiais críticos](images/materiais_criticos.png)

Outros gráficos disponíveis na pasta [`images/`](images/): OTD, lead time, cobertura, valor do estoque e carteira de pedidos.

## Objetivos de negócio

O projeto responde a perguntas comuns de PCP e Supply Chain:

- Qual percentual de ordens foi concluído no prazo?
- Qual é o lead time médio das ordens?
- Onde está concentrado o backlog produtivo?
- Quais causas explicam a maior parte dos atrasos?
- Quanto foi planejado e quanto foi efetivamente produzido?
- Quais materiais estão abaixo do estoque de segurança?
- Qual é a cobertura e o valor financeiro do estoque?
- Qual é o valor da carteira de pedidos ainda não atendida?

## Tecnologias

- Python
- Pandas e NumPy
- SQLite e SQL
- Matplotlib e Seaborn
- Jupyter Notebook
- Git e GitHub

## Arquitetura do fluxo

```text
CSV fictício
    ↓
Validação e tratamento com Pandas
    ↓
Banco de dados SQLite
    ↓
Views e consultas SQL
    ↓
Indicadores em CSV/JSON
    ↓
Gráficos e notebook analítico
```

## Estrutura do repositório

```text
pcp-analytics-python-sql/
├── data/
│   ├── raw/                  # Bases originais fictícias
│   └── processed/            # Bases tratadas pelo ETL
├── database/
│   └── pcp.db                # Banco SQLite pronto
├── docs/
│   ├── dicionario_dados.md
│   └── modelo_dados.md
├── images/                   # Gráficos exportados
├── notebooks/
│   └── analise_exploratoria.ipynb
├── outputs/                  # KPIs e tabelas analíticas
├── sql/
│   ├── schema.sql
│   ├── views.sql
│   └── consultas.sql
├── src/
│   ├── config.py
│   ├── gerar_dados.py
│   ├── etl.py
│   ├── indicadores.py
│   ├── visualizacoes.py
│   └── run_all.py
├── tests/
│   └── test_pipeline.py
├── executar_projeto.bat
├── requirements.txt
└── README.md
```

## Pré-requisitos

- Windows 10/11, Linux ou macOS;
- Python 3.11 ou 3.12 recomendado;
- aproximadamente 500 MB livres;
- Git e VS Code são opcionais, mas recomendados.

Não é necessário instalar um servidor de banco: o SQLite é acessado pela biblioteca padrão do Python.

## Como executar

### 1. Clone o repositório

```bash
git clone https://github.com/Jotamunds/pcp-analytics-python-sql.git
cd pcp-analytics-python-sql
```

### 2. Crie e ative o ambiente virtual

```bash
python -m venv .venv
```

No Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

No Prompt de Comando:

```bat
.venv\Scripts\activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Execute todo o pipeline

```bash
python -m src.run_all
```

No Windows, também é possível executar o arquivo `executar_projeto.bat`.

### 5. Abra o notebook

```bash
jupyter notebook notebooks/analise_exploratoria.ipynb
```

## Execução por etapa

```bash
python -m src.gerar_dados
python -m src.etl
python -m src.indicadores
python -m src.visualizacoes
```

## SQL demonstrado

O arquivo [`sql/consultas.sql`](sql/consultas.sql) contém exemplos de:

- `SELECT`, `WHERE`, `GROUP BY` e `ORDER BY`;
- `INNER JOIN`;
- `CASE WHEN`;
- CTEs com `WITH`;
- funções de janela, incluindo acumulado e ranking;
- consultas sobre views.

Exemplo de backlog de ordens atrasadas:

```sql
SELECT
    centro_trabalho,
    COUNT(*) AS ordens_atrasadas
FROM ordens_producao
WHERE status = 'atrasada'
GROUP BY centro_trabalho
ORDER BY ordens_atrasadas DESC;
```

## Indicadores implementados

1. OTD — percentual de ordens concluídas no prazo;
2. lead time médio;
3. ordens atrasadas em aberto;
4. backlog por centro de trabalho;
5. Pareto dos motivos de atraso;
6. produção planejada versus realizada;
7. materiais abaixo do estoque de segurança;
8. cobertura de estoque;
9. valor financeiro do estoque;
10. carteira de pedidos em aberto.

## Qualidade e validação

O ETL verifica:

- presença das colunas obrigatórias;
- chaves nulas ou duplicadas;
- campos numéricos inválidos ou negativos;
- ordens concluídas sem data de término;
- pedidos entregues sem data de entrega;
- reconciliação da quantidade de linhas entre CSV e SQLite.

Para executar os testes:

```bash
python -m unittest discover -s tests -v
```

## Próximas evoluções possíveis

- dashboard interativo com Power BI, Streamlit ou Plotly;
- previsão de atrasos e demanda;
- integração com uma API ou extração automatizada de ERP;
- análise de capacidade por recurso e turno;
- simulação de estoque e ponto de reposição;
- implantação em banco PostgreSQL.

## Autor

**João Gabriel Vieira da Silva**  
Projeto desenvolvido para demonstrar competências em análise de dados, PCP, Python, Pandas, SQL, modelagem de banco e visualização.
