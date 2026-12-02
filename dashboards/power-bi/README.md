# Dashboard Power BI

O arquivo `Executive Dashboard - Orders.pbix` tem **~213 MB** e ultrapassa o limite de 100 MB do GitHub,
por isso **não está versionado** (e `*.pbix` está no `.gitignore`).

## Onde baixar
Baixe na aba **[Releases](../../../../releases)** do repositório.

## Como abrir
1. Suba o banco e carregue os dados (veja o README principal).
2. Abra o `.pbix` no Power BI Desktop.
3. Em **Transformar dados → Configurações da fonte de dados**, aponte para o seu PostgreSQL
   (`localhost`, banco `orders_db`, tabela `order_fulfillment`).
