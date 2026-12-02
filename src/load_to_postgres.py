"""
Carrega o CSV de pedidos no PostgreSQL com upsert em lotes (idempotente).

Rodar duas vezes com o mesmo arquivo NÃO duplica dados: cada linha recebe um
record_id (MD5 de po_number|material|plant|sold_to_party) e, se já existir,
é atualizada.

Configuração via variáveis de ambiente / arquivo .env (veja .env.example).

Uso:
    python src/load_to_postgres.py
    python src/load_to_postgres.py --csv data/dados_ficticios.csv --batch-size 10000
"""
import argparse
import hashlib
import os
import sys
from pathlib import Path

import pandas as pd
import psycopg2
from dotenv import load_dotenv
from psycopg2 import sql
from psycopg2.extras import execute_values

TABLE_NAME = "order_fulfillment"
CHAVE_NATURAL = ["po_number", "material", "plant", "sold_to_party"]


def gerar_id(po_number, material, plant, sold_to_party):
    """ID determinístico a partir da chave natural do pedido."""
    texto = f"{po_number}|{material}|{plant}|{sold_to_party}"
    return hashlib.md5(texto.encode()).hexdigest()  # não é uso criptográfico


def conectar():
    """Abre a conexão lendo as credenciais do ambiente (nunca do código)."""
    load_dotenv()
    senha = os.getenv("DB_PASSWORD")
    if not senha:
        sys.exit("Erro: defina DB_PASSWORD no arquivo .env (copie de .env.example).")
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "orders_db"),
        user=os.getenv("DB_USER", "postgres"),
        password=senha,
    )


def montar_query(colunas):
    """INSERT ... ON CONFLICT montado com identificadores escapados."""
    return sql.SQL(
        "INSERT INTO {tabela} (record_id, {colunas}) VALUES %s "
        "ON CONFLICT (record_id) DO UPDATE SET {updates}, updated_at = NOW()"
    ).format(
        tabela=sql.Identifier(TABLE_NAME),
        colunas=sql.SQL(", ").join(map(sql.Identifier, colunas)),
        updates=sql.SQL(", ").join(
            sql.SQL("{c} = EXCLUDED.{c}").format(c=sql.Identifier(c)) for c in colunas
        ),
    )


def carregar(csv_path, batch_size, separador):
    conn = conectar()
    total = 0
    try:
        with conn.cursor() as cur:
            for lote in pd.read_csv(csv_path, sep=separador, chunksize=batch_size):
                faltando = [c for c in CHAVE_NATURAL if c not in lote.columns]
                if faltando:
                    sys.exit(f"Erro: colunas obrigatórias ausentes no CSV: {faltando}")

                colunas = list(lote.columns)
                ids = [gerar_id(*chave) for chave in lote[CHAVE_NATURAL].itertuples(index=False)]

                # NaN → None (NULL no banco) e tipos numpy → tipos nativos do Python
                valores = lote.astype(object).where(lote.notna(), None).values.tolist()
                linhas = [[rid, *linha] for rid, linha in zip(ids, valores)]

                execute_values(cur, montar_query(colunas), linhas)
                conn.commit()

                total += len(lote)
                print(f"{total:,} linhas processadas...")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    print(f"Concluído! Total: {total:,} linhas.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--csv", default="data/dados_ficticios.csv", type=Path, help="Caminho do CSV")
    p.add_argument("--sep", default=";", help="Separador do CSV (padrão: ;)")
    p.add_argument("--batch-size", default=5000, type=int, help="Linhas por lote (padrão: 5000)")
    args = p.parse_args()

    if not args.csv.exists():
        sys.exit(f"Erro: arquivo não encontrado: {args.csv}\n"
                 "Gere dados de exemplo com: python src/generate_data.py")
    carregar(args.csv, args.batch_size, args.sep)


if __name__ == "__main__":
    main()
