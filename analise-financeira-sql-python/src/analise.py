"""Roda as consultas SQL, salva os resultados em CSV e gera os gráficos.

Uso (depois de rodar gerar_dados.py):
    python src/analise.py
"""
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # permite salvar gráficos sem abrir janela
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CAMINHO_BANCO = BASE_DIR / "data" / "financeiro.db"
PASTA_CONSULTAS = BASE_DIR / "sql" / "consultas"
PASTA_RESULTADOS = BASE_DIR / "resultados"
PASTA_IMAGENS = BASE_DIR / "images"

AZUL = "#2B6CB0"
LARANJA = "#C05621"
CINZA = "#4A5568"


def rodar_consulta(nome_arquivo, conexao):
    """Lê um arquivo .sql da pasta de consultas e devolve o resultado como DataFrame."""
    sql = (PASTA_CONSULTAS / nome_arquivo).read_text(encoding="utf-8")
    return pd.read_sql_query(sql, conexao)


def estilo_basico(ax, titulo):
    ax.set_title(titulo, loc="left", fontsize=13, fontweight="bold", color="#1A202C")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#E2E8F0", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=CINZA)


def grafico_receita_despesa(df):
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(df["mes"], df["receita"] / 1e6, color=AZUL, linewidth=2, label="Receita")
    ax.plot(df["mes"], df["despesa"] / 1e6, color=LARANJA, linewidth=2, label="Despesa")
    estilo_basico(ax, "Receita x despesa por mês (R$ milhões)")
    ax.set_xticks(range(0, len(df), 3))
    ax.set_xticklabels(df["mes"][::3])
    ax.set_ylim(bottom=0)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(PASTA_IMAGENS / "01_receita_despesa_mensal.png", dpi=150)
    plt.close(fig)


def grafico_categorias(df):
    df = df.sort_values("percentual")
    fig, ax = plt.subplots(figsize=(9, 5))
    barras = ax.barh(df["categoria"], df["percentual"], color=AZUL, height=0.6)
    estilo_basico(ax, "Participação de cada categoria nas despesas (%)")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color="#E2E8F0", linewidth=0.8)
    for barra, valor in zip(barras, df["percentual"]):
        ax.text(valor + 0.4, barra.get_y() + barra.get_height() / 2, f"{valor:.1f}%",
                va="center", color=CINZA, fontsize=10)
    ax.set_xlim(0, df["percentual"].max() * 1.15)
    fig.tight_layout()
    fig.savefig(PASTA_IMAGENS / "02_gasto_por_categoria.png", dpi=150)
    plt.close(fig)


def grafico_inadimplencia(df):
    fig, ax = plt.subplots(figsize=(7, 5))
    barras = ax.bar(df["segmento"], df["taxa_inadimplencia_pct"], color=AZUL, width=0.5)
    estilo_basico(ax, "Taxa de inadimplência por segmento (%)")
    for barra, valor in zip(barras, df["taxa_inadimplencia_pct"]):
        ax.text(barra.get_x() + barra.get_width() / 2, valor + 0.6, f"{valor:.1f}%",
                ha="center", color=CINZA, fontsize=11)
    ax.set_ylim(0, df["taxa_inadimplencia_pct"].max() * 1.2)
    fig.tight_layout()
    fig.savefig(PASTA_IMAGENS / "03_inadimplencia_por_segmento.png", dpi=150)
    plt.close(fig)


def main():
    PASTA_RESULTADOS.mkdir(exist_ok=True)
    PASTA_IMAGENS.mkdir(exist_ok=True)
    conexao = sqlite3.connect(CAMINHO_BANCO)

    resultados = {}
    for arquivo in sorted(PASTA_CONSULTAS.glob("*.sql")):
        df = rodar_consulta(arquivo.name, conexao)
        resultados[arquivo.stem] = df
        df.to_csv(PASTA_RESULTADOS / f"{arquivo.stem}.csv", index=False)
        print(f"\n=== {arquivo.stem} ===")
        print(df.to_string(index=False))

    conexao.close()

    grafico_receita_despesa(resultados["01_receita_despesa_mensal"])
    grafico_categorias(resultados["02_gasto_por_categoria"])
    grafico_inadimplencia(resultados["04_inadimplencia_por_segmento"])
    print(f"\nGráficos salvos em {PASTA_IMAGENS}")


if __name__ == "__main__":
    main()
