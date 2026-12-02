# 📦 Orders BI Pipeline

Pipeline de dados ponta a ponta para **análise de pedidos (order fulfillment)**: geração de dados fictícios → carga idempotente em **PostgreSQL** → dashboards executivos em **Tableau** e **Power BI**.

> Todos os dados são **fictícios**, gerados por script. Nenhuma informação real de clientes ou empresas.

## 🏗️ Arquitetura

```mermaid
flowchart LR
    A["generate_data.py<br/>CSV fictício"] --> B["load_to_postgres.py<br/>upsert em lotes"]
    B --> C[("PostgreSQL<br/>order_fulfillment")]
    C --> D["Tableau<br/>Executive Dashboard"]
    C --> E["Power BI<br/>Executive Dashboard"]
```

## 🧰 Stack
Python (pandas, numpy, psycopg2) · PostgreSQL 16 · Docker Compose · Tableau · Power BI

## 📊 Dashboard executivo

Visões construídas sobre a tabela `order_fulfillment`:

| Visual | O que mostra |
|---|---|
| Total Recebido (USD) | Valor total de pedidos recebidos |
| Ticket Médio | Valor médio por pedido |
| Taxa de Rejeição | % de pedidos rejeitados |
| Lead Time | Dias entre criação do pedido e entrega |
| Entradas vs. Entregas (semanal) | Volume de pedidos recebidos x entregues por semana |
| Composição de Receita por Marca | Participação de cada marca na receita |
| Receita por Distrito | Receita por distrito de vendas |
| Top Clientes por Receita | Ranking dos maiores clientes |
| Motivos de Rejeição | Volume por motivo de rejeição |

<!-- TODO: adicione prints em docs/images/ e descomente:
![Dashboard Tableau](docs/images/tableau-dashboard.png)
![Dashboard Power BI](docs/images/powerbi-dashboard.png)
-->

## 📁 Estrutura

```
bi-orders-pipeline/
├── src/
│   ├── generate_data.py        # gera CSV fictício (mesmo schema do original)
│   └── load_to_postgres.py     # carga em lotes com upsert idempotente
├── sql/01_schema.sql           # DDL da tabela + índices
├── dashboards/
│   ├── tableau/                # workbook .twb
│   └── power-bi/               # instruções (o .pbix está nas Releases)
├── docs/data_dictionary.md     # dicionário de dados e fórmulas
├── assets/                     # imagens usadas nos dashboards
├── docker-compose.yml          # PostgreSQL local
├── .env.example                # modelo de configuração
└── requirements.txt
```

## ▶️ Como executar

**Requisitos:** Python 3.9+ e Docker (ou um PostgreSQL já instalado).

```bash
# 1. Clone e instale as dependências
git clone https://github.com/SEU-USUARIO/bi-orders-pipeline.git
cd bi-orders-pipeline
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure as credenciais
cp .env.example .env          # edite DB_PASSWORD

# 3. Suba o PostgreSQL (cria a tabela automaticamente)
docker compose up -d

# 4. Gere os dados fictícios (100 mil linhas ≈ 30 MB)
python src/generate_data.py
#    Para o volume do projeto original (~2 milhões de linhas, ~600 MB):
#    python src/generate_data.py --rows 2000000

# 5. Carregue no banco
python src/load_to_postgres.py
```

Sem Docker? Crie o banco manualmente e rode `sql/01_schema.sql`:
```bash
psql -U postgres -c "CREATE DATABASE orders_db;"
psql -U postgres -d orders_db -f sql/01_schema.sql
```

### Abrindo os dashboards
- **Tableau:** abra `dashboards/tableau/executive-dashboard-orders.twb` e informe a senha do banco quando solicitado.
- **Power BI:** baixe o `.pbix` na aba [Releases](../../releases) e veja [dashboards/power-bi/README.md](dashboards/power-bi/README.md).

## 🔍 Decisões técnicas

- **Upsert idempotente:** cada linha recebe um `record_id` (MD5 da chave natural `po_number | material | plant | sold_to_party`). Rodar a carga duas vezes não duplica registros; apenas atualiza `updated_at`.
- **Carga em lotes:** o CSV é lido em *chunks* (`--batch-size`) e inserido com `execute_values`, mantendo o uso de memória baixo mesmo com milhões de linhas.
- **Credenciais fora do código:** configuração via `.env` (ignorado pelo Git) e SQL com identificadores escapados (`psycopg2.sql`).
- **Dados reproduzíveis:** o gerador usa semente fixa (`--seed`), então o mesmo comando gera sempre o mesmo dataset.

## 📄 Licença

Distribuído sob a licença MIT. Veja [LICENSE](LICENSE).
