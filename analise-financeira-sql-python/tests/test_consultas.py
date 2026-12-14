"""Testa as consultas SQL com um banco minúsculo, onde dá para conferir os resultados na mão.

Rodar com:  pytest
"""
import sqlite3
from pathlib import Path

import pandas as pd
import pytest

BASE_DIR = Path(__file__).resolve().parent.parent
SCHEMA = BASE_DIR / "sql" / "01_schema.sql"
CONSULTAS = BASE_DIR / "sql" / "consultas"


@pytest.fixture
def conexao():
    con = sqlite3.connect(":memory:")
    con.executescript(SCHEMA.read_text(encoding="utf-8"))

    con.executemany("INSERT INTO clientes VALUES (?, ?, ?, ?, ?)", [
        (1, "Ana", "Básico", "São Paulo", "2024-01-01"),
        (2, "Bruno", "Premium", "Rio de Janeiro", "2024-01-01"),
    ])
    con.executemany("INSERT INTO categorias VALUES (?, ?, ?)", [
        (1, "Salário", "receita"),
        (2, "Moradia", "despesa"),
        (3, "Lazer", "despesa"),
    ])
    con.executemany("INSERT INTO transacoes VALUES (?, ?, ?, ?, ?)", [
        (1, 1, 1, "2026-01-05", 1000),  # Ana: salário
        (2, 1, 2, "2026-01-10", 400),   # Ana: moradia
        (3, 1, 3, "2026-02-10", 100),   # Ana: lazer
        (4, 2, 1, "2026-01-05", 5000),  # Bruno: salário
        (5, 2, 3, "2026-02-12", 500),   # Bruno: lazer
    ])
    con.executemany("INSERT INTO emprestimos VALUES (?, ?, ?, ?, ?, ?, ?)", [
        (1, 1, 5000, 2.0, 12, "2026-01-01", "atrasado"),
        (2, 1, 3000, 2.0, 12, "2026-01-01", "quitado"),
        (3, 2, 10000, 1.5, 24, "2026-01-01", "em_dia"),
    ])
    con.commit()
    yield con
    con.close()


def rodar(nome, con):
    return pd.read_sql_query((CONSULTAS / nome).read_text(encoding="utf-8"), con)


def test_receita_despesa_mensal(conexao):
    df = rodar("01_receita_despesa_mensal.sql", conexao)
    jan = df[df["mes"] == "2026-01"].iloc[0]
    fev = df[df["mes"] == "2026-02"].iloc[0]
    assert (jan["receita"], jan["despesa"], jan["saldo"]) == (6000, 400, 5600)
    assert (fev["receita"], fev["despesa"], fev["saldo"]) == (0, 600, -600)


def test_gasto_por_categoria(conexao):
    df = rodar("02_gasto_por_categoria.sql", conexao)
    assert df.loc[0, "categoria"] == "Lazer"
    assert df.loc[0, "percentual"] == 60.0
    assert df["percentual"].sum() == 100.0


def test_top_clientes_saldo(conexao):
    df = rodar("03_top_clientes_saldo.sql", conexao)
    assert list(df["nome"]) == ["Bruno", "Ana"]
    assert df.loc[0, "saldo"] == 4500
    assert df.loc[1, "saldo"] == 500


def test_inadimplencia(conexao):
    df = rodar("04_inadimplencia_por_segmento.sql", conexao).set_index("segmento")
    assert df.loc["Básico", "taxa_inadimplencia_pct"] == 50.0
    assert df.loc["Premium", "taxa_inadimplencia_pct"] == 0.0


def test_gasto_medio_por_segmento(conexao):
    df = rodar("05_gasto_medio_por_segmento.sql", conexao).set_index("segmento")
    assert df.loc["Básico", "gasto_medio_mensal"] == 250  # (400 + 100) / 2 meses
    assert df.loc["Premium", "gasto_medio_mensal"] == 500


def test_variacao_mensal(conexao):
    df = rodar("06_variacao_mensal_despesas.sql", conexao)
    assert pd.isna(df.loc[0, "variacao_pct"])  # o primeiro mês não tem mês anterior
    assert df.loc[1, "variacao_pct"] == 50.0  # de 400 para 600
