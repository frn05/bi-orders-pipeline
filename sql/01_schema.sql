-- Tabela fato de pedidos (order fulfillment).
-- record_id = MD5(po_number | material | plant | sold_to_party) → chave de upsert idempotente.

CREATE TABLE IF NOT EXISTS order_fulfillment (
    record_id                              CHAR(32)       PRIMARY KEY,

    -- Pedido / material / cliente
    po_number                              VARCHAR(20)    NOT NULL,
    material                               VARCHAR(20)    NOT NULL,
    plant                                  VARCHAR(10)    NOT NULL,
    sold_to_party                          VARCHAR(20)    NOT NULL,
    sold_to_party_text                     VARCHAR(100),
    customer_number                        INTEGER,
    territory_manager                      VARCHAR(10),
    material_text                          VARCHAR(100),
    material_type                          VARCHAR(10),
    brand                                  VARCHAR(10),
    brand_text                             VARCHAR(100),
    plant_text                             VARCHAR(100),

    -- Organização de vendas
    company_code                           INTEGER,
    distribution_channel                   INTEGER,
    sales_doc_type                         VARCHAR(10),
    sales_doc_type_text                    VARCHAR(50),
    incoterms                              VARCHAR(10),
    payment_terms                          VARCHAR(20),
    currency                               CHAR(3),
    order_source                           VARCHAR(20),

    -- Status
    delivery_status_line_text              VARCHAR(30),
    rejection_status                       VARCHAR(20),
    reason_for_rejection_text              VARCHAR(50),
    sales_district                         VARCHAR(10),
    sales_district_text                    VARCHAR(50),

    -- Datas
    created_on_header                      DATE,
    calendar_day                           DATE,
    week_begin                             DATE,
    week_end                               DATE,
    edi_ship_date                          DATE,
    edi_delivery_date                      DATE,
    orig_cust_requested_date               DATE,

    -- Métricas
    order_quantity                         NUMERIC(18,2),
    incoming_orders_value_usd              NUMERIC(18,2),
    incoming_document_value                NUMERIC(18,2),
    customer_expected_price                NUMERIC(18,2),
    incoming_orders_value_budget_rate_usd  NUMERIC(18,2),

    -- Auditoria
    created_at                             TIMESTAMPTZ    NOT NULL DEFAULT NOW(),
    updated_at                             TIMESTAMPTZ    NOT NULL DEFAULT NOW()
);

-- Índices para os filtros mais comuns dos dashboards
CREATE INDEX IF NOT EXISTS idx_of_calendar_day    ON order_fulfillment (calendar_day);
CREATE INDEX IF NOT EXISTS idx_of_sold_to_party   ON order_fulfillment (sold_to_party);
CREATE INDEX IF NOT EXISTS idx_of_district        ON order_fulfillment (sales_district);
CREATE INDEX IF NOT EXISTS idx_of_delivery_status ON order_fulfillment (delivery_status_line_text);
