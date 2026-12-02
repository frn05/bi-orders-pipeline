"""
Gera dados fictícios de pedidos com o mesmo schema do CSV usado nos dashboards.

O arquivo original tinha ~2 milhões de linhas (~600 MB), grande demais para o GitHub.
Este script recria dados equivalentes, de forma reproduzível (mesma --seed = mesmo resultado).

Uso:
    python src/generate_data.py                      # 100 mil linhas (demo rápida)
    python src/generate_data.py --rows 2000000       # volume próximo do original
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

COLUNAS = [
    "po_number", "material", "plant", "sold_to_party", "sold_to_party_text",
    "customer_number", "territory_manager", "material_text", "material_type",
    "brand", "brand_text", "plant_text", "company_code", "distribution_channel",
    "sales_doc_type", "sales_doc_type_text", "incoterms", "payment_terms",
    "currency", "order_source", "delivery_status_line_text", "rejection_status",
    "reason_for_rejection_text", "sales_district", "sales_district_text",
    "created_on_header", "calendar_day", "week_begin", "week_end",
    "edi_ship_date", "edi_delivery_date", "orig_cust_requested_date",
    "order_quantity", "incoming_orders_value_usd", "incoming_document_value",
    "customer_expected_price", "incoming_orders_value_budget_rate_usd",
]

N_MATERIAIS, N_PLANTAS, N_CLIENTES = 200, 20, 300
N_GERENTES, N_MARCAS, N_DISTRITOS = 25, 15, 10
TIPOS_DOC = {"ZCR": "Credit Memo", "ZRE": "Return", "ZOR": "Standard Order"}
MOTIVOS = ["Credit Hold", "Out of Stock", "Customer Cancelled"]
STATUS_ENTREGA = ["Pending", "In Transit", "Delayed", "Completed"]
TAXA_REJEICAO = 0.25


def _rotulo(prefixo, numeros, largura):
    return np.char.add(prefixo, np.char.zfill(numeros.astype(str), largura))


def gerar_lote(inicio, n, rng, tipo_material, data_ini, n_dias):
    """Gera `n` linhas, numerando os pedidos a partir de `inicio` (1-based)."""
    escolha = lambda opcoes: rng.choice(np.array(opcoes, dtype=object), n)

    mat = rng.integers(1, N_MATERIAIS + 1, n)
    planta = rng.integers(1, N_PLANTAS + 1, n)
    cliente = rng.integers(1, N_CLIENTES + 1, n)
    marca = rng.integers(1, N_MARCAS + 1, n)
    distrito = rng.integers(1, N_DISTRITOS + 1, n)
    tipo_doc = rng.choice(list(TIPOS_DOC), n)

    # Datas: criação → envio (0-5 dias) → entrega (envio + [-4, +10] dias)
    criado = data_ini + rng.integers(0, n_dias + 1, n).astype("timedelta64[D]")
    envio = criado + rng.integers(0, 6, n).astype("timedelta64[D]")
    entrega = envio + (rng.integers(-2, 4, n) + rng.integers(-2, 8, n)).astype("timedelta64[D]")
    solicitado = criado + rng.integers(0, 8, n).astype("timedelta64[D]")
    dia_semana = ((criado.astype("datetime64[D]").astype(int) + 3) % 7)  # 0 = segunda
    semana_ini = criado - dia_semana.astype("timedelta64[D]")
    semana_fim = semana_ini + np.timedelta64(6, "D")

    # Rejeição: o motivo só existe quando o pedido foi rejeitado
    rejeitado = rng.random(n) < TAXA_REJEICAO
    motivo = np.where(rejeitado, rng.choice(MOTIVOS, n), None)
    status_rej = np.where(rejeitado, "Rejected", None)

    # Valores: valor = quantidade × preço; documento e orçamento variam em torno dele
    qtd = np.round(rng.uniform(1, 5000, n), 2)
    preco = np.round(rng.uniform(5, 500, n), 2)
    valor = np.round(qtd * preco, 2)

    return pd.DataFrame({
        "po_number": _rotulo("PO", np.arange(inicio, inicio + n), 8),
        "material": _rotulo("MAT", mat, 5),
        "plant": _rotulo("PL", planta, 2),
        "sold_to_party": _rotulo("CUST", cliente, 4),
        "sold_to_party_text": np.char.add("Cliente ", cliente.astype(str)),
        "customer_number": np.char.zfill(cliente.astype(str), 4),
        "territory_manager": np.char.add("TM", rng.integers(1, N_GERENTES + 1, n).astype(str)),
        "material_text": np.char.add("Material ", mat.astype(str)),
        "material_type": tipo_material[mat - 1],
        "brand": np.char.add("BR", marca.astype(str)),
        "brand_text": np.char.add("Marca ", marca.astype(str)),
        "plant_text": np.char.add("Planta ", planta.astype(str)),
        "company_code": rng.choice([1000, 2000, 3000], n),
        "distribution_channel": rng.choice([10, 20, 30], n),
        "sales_doc_type": tipo_doc,
        "sales_doc_type_text": [TIPOS_DOC[t] for t in tipo_doc],
        "incoterms": escolha(["EXW", "FOB", "CIF", "DDP"]),
        "payment_terms": escolha(["NET30", "NET60", "NET90", "PREPAID"]),
        "currency": escolha(["BRL", "USD", "EUR"]),
        "order_source": escolha(["Portal", "EDI", "Manual"]),
        "delivery_status_line_text": escolha(STATUS_ENTREGA),
        "rejection_status": status_rej,
        "reason_for_rejection_text": motivo,
        "sales_district": np.char.add("DIST", distrito.astype(str)),
        "sales_district_text": np.char.add("Distrito ", distrito.astype(str)),
        "created_on_header": criado,
        "calendar_day": criado,
        "week_begin": semana_ini,
        "week_end": semana_fim,
        "edi_ship_date": envio,
        "edi_delivery_date": entrega,
        "orig_cust_requested_date": solicitado,
        "order_quantity": qtd,
        "incoming_orders_value_usd": valor,
        "incoming_document_value": np.round(valor * rng.uniform(0.95, 1.0, n), 2),
        "customer_expected_price": preco,
        "incoming_orders_value_budget_rate_usd": np.round(valor * rng.uniform(0.90, 1.05, n), 2),
    })[COLUNAS]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--rows", type=int, default=100_000, help="Número de linhas (padrão: 100000)")
    p.add_argument("--output", default="data/dados_ficticios.csv", help="Arquivo de saída")
    p.add_argument("--seed", type=int, default=42, help="Semente aleatória (reprodutibilidade)")
    p.add_argument("--start", default="2024-01-01", help="Primeira data de criação")
    p.add_argument("--end", default="2026-07-26", help="Última data de criação")
    p.add_argument("--chunk", type=int, default=200_000, help="Linhas geradas por vez (controla memória)")
    args = p.parse_args()

    rng = np.random.default_rng(args.seed)
    data_ini = np.datetime64(args.start, "D")
    n_dias = int((np.datetime64(args.end, "D") - data_ini).astype(int))
    # cada material tem um tipo fixo (ZRAW 38%, ZSEMI 36%, ZFIN 26%)
    tipo_material = rng.choice(["ZRAW", "ZSEMI", "ZFIN"], N_MATERIAIS, p=[0.38, 0.36, 0.26])

    saida = Path(args.output)
    saida.parent.mkdir(parents=True, exist_ok=True)
    gerado = 0
    while gerado < args.rows:
        n = min(args.chunk, args.rows - gerado)
        lote = gerar_lote(gerado + 1, n, rng, tipo_material, data_ini, n_dias)
        lote.to_csv(saida, sep=";", index=False, header=(gerado == 0),
                    mode="w" if gerado == 0 else "a", lineterminator="\n")
        gerado += n
        print(f"{gerado:,} / {args.rows:,} linhas")
    print(f"Arquivo gerado: {saida} ({saida.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
