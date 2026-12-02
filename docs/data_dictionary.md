# Dicionário de dados — `order_fulfillment`

Uma linha por item de pedido. Todos os dados são **fictícios**.

## Chave
| Coluna | Descrição |
|---|---|
| `record_id` | MD5 de `po_number\|material\|plant\|sold_to_party`. Chave primária usada no upsert. |
| `po_number` | Número do pedido (`PO00000001`). |

## Dimensões
| Coluna | Descrição | Valores |
|---|---|---|
| `material`, `material_text` | Código e nome do material | 200 materiais (`MAT00001`…) |
| `material_type` | Tipo do material | `ZRAW` (matéria-prima), `ZSEMI` (semiacabado), `ZFIN` (acabado) |
| `brand`, `brand_text` | Marca | 15 marcas |
| `plant`, `plant_text` | Planta/fábrica | 20 plantas |
| `sold_to_party`, `sold_to_party_text`, `customer_number` | Cliente | 300 clientes |
| `territory_manager` | Gerente de território | `TM1`…`TM25` |
| `sales_district`, `sales_district_text` | Distrito de vendas | 10 distritos |
| `company_code` | Empresa | 1000, 2000, 3000 |
| `distribution_channel` | Canal de distribuição | 10, 20, 30 |
| `sales_doc_type`, `sales_doc_type_text` | Tipo de documento | `ZOR` Standard Order · `ZRE` Return · `ZCR` Credit Memo |
| `incoterms` | Condição de frete | EXW, FOB, CIF, DDP |
| `payment_terms` | Condição de pagamento | NET30, NET60, NET90, PREPAID |
| `currency` | Moeda do documento | BRL, USD, EUR |
| `order_source` | Origem do pedido | Portal, EDI, Manual |

## Status
| Coluna | Descrição | Valores |
|---|---|---|
| `delivery_status_line_text` | Status da entrega | Pending, In Transit, Delayed, Completed |
| `rejection_status` | `Rejected` se o pedido foi rejeitado; nulo caso contrário | ~25% rejeitados |
| `reason_for_rejection_text` | Motivo (só preenchido quando rejeitado) | Credit Hold, Out of Stock, Customer Cancelled |

## Datas
| Coluna | Descrição |
|---|---|
| `created_on_header`, `calendar_day` | Data de criação do pedido (iguais) |
| `week_begin`, `week_end` | Segunda e domingo da semana de criação |
| `edi_ship_date` | Envio: criação + 0 a 5 dias |
| `edi_delivery_date` | Entrega: envio − 4 a + 10 dias |
| `orig_cust_requested_date` | Data pedida pelo cliente: criação + 0 a 7 dias |

## Métricas
| Coluna | Descrição |
|---|---|
| `order_quantity` | Quantidade (1 – 5.000) |
| `customer_expected_price` | Preço unitário esperado (5 – 500) |
| `incoming_orders_value_usd` | Valor do pedido em USD = quantidade × preço |
| `incoming_document_value` | Valor do documento (95–100% do valor em USD) |
| `incoming_orders_value_budget_rate_usd` | Valor na taxa orçamentária (90–105% do valor em USD) |

## Auditoria
`created_at` e `updated_at` são preenchidas pelo banco (`updated_at` muda a cada upsert).

## Métricas calculadas no dashboard Tableau
| Métrica | Fórmula |
|---|---|
| Taxa de Rejeição | `COUNTD(pedidos com rejection_status) / COUNTD(po_number)` |
| Lead Time (dias) | `DATEDIFF('day', created_on_header, edi_delivery_date)` |
| Ticket Médio | `SUM(incoming_orders_value_usd) / COUNTD(po_number)` |
