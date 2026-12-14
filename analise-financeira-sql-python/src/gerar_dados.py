"""Gera um banco SQLite com dados financeiros FICTÍCIOS (nada aqui é real).

Uso:
    python src/gerar_dados.py
"""
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CAMINHO_BANCO = BASE_DIR / "data" / "financeiro.db"
CAMINHO_SCHEMA = BASE_DIR / "sql" / "01_schema.sql"

random.seed(42)  # com a mesma semente, os dados gerados são sempre os mesmos

QTD_CLIENTES = 200
MESES = [(ano, mes) for ano in (2025, 2026) for mes in range(1, 13)][:22]  # jan/2025 a out/2026

PRIMEIROS_NOMES = [
    "Ana", "Bruno", "Carla", "Diego", "Elisa", "Fábio", "Gabriela", "Henrique", "Isabela",
    "João", "Karen", "Leonardo", "Marina", "Nicolas", "Olívia", "Paulo", "Rafaela", "Samuel",
    "Tatiana", "Vitor", "Larissa", "Matheus", "Bianca", "Lucas", "Camila",
]
SOBRENOMES = [
    "Silva", "Souza", "Oliveira", "Santos", "Lima", "Pereira", "Costa", "Ferreira", "Rodrigues",
    "Almeida", "Nascimento", "Carvalho", "Gomes", "Martins", "Araújo", "Ribeiro", "Barbosa",
    "Rocha", "Dias", "Moreira",
]
CIDADES = [
    "São Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba",
    "Porto Alegre", "Salvador", "Recife", "Brasília",
]

# (id, nome, tipo)
CATEGORIAS = [
    (1, "Salário", "receita"),
    (2, "Freelance", "receita"),
    (3, "Rendimentos", "receita"),
    (4, "Moradia", "despesa"),
    (5, "Alimentação", "despesa"),
    (6, "Transporte", "despesa"),
    (7, "Lazer", "despesa"),
    (8, "Saúde", "despesa"),
    (9, "Educação", "despesa"),
    (10, "Assinaturas", "despesa"),
]

# salário base de cada segmento
SALARIO_BASE = {"Básico": 2800, "Premium": 8500, "Empresarial": 16000}

# chance de cada status de empréstimo: (em_dia, atrasado, quitado)
PESOS_STATUS = {
    "Básico": (0.50, 0.30, 0.20),
    "Premium": (0.60, 0.15, 0.25),
    "Empresarial": (0.65, 0.08, 0.27),
}


def data_aleatoria(inicio, fim):
    return inicio + timedelta(days=random.randint(0, (fim - inicio).days))


def gerar_clientes():
    clientes = []
    for id_cliente in range(1, QTD_CLIENTES + 1):
        nome = f"{random.choice(PRIMEIROS_NOMES)} {random.choice(SOBRENOMES)}"
        segmento = random.choices(["Básico", "Premium", "Empresarial"], weights=[60, 30, 10])[0]
        cadastro = data_aleatoria(date(2023, 1, 1), date(2024, 12, 31))
        clientes.append((id_cliente, nome, segmento, random.choice(CIDADES), cadastro.isoformat()))
    return clientes


def gerar_transacoes(clientes):
    transacoes = []
    id_transacao = 1

    def adicionar(id_cliente, id_categoria, ano, mes, dia, valor):
        nonlocal id_transacao
        transacoes.append((id_transacao, id_cliente, id_categoria,
                           date(ano, mes, dia).isoformat(), round(valor, 2)))
        id_transacao += 1

    for id_cliente, _, segmento, _, _ in clientes:
        base = SALARIO_BASE[segmento] * random.uniform(0.8, 1.2)  # cada cliente ganha diferente

        for ano, mes in MESES:
            # --- receitas ---
            adicionar(id_cliente, 1, ano, mes, 5, base * random.uniform(0.97, 1.03))
            if random.random() < 0.20:
                adicionar(id_cliente, 2, ano, mes, 15, base * random.uniform(0.10, 0.30))
            if segmento != "Básico" and random.random() < 0.60:
                adicionar(id_cliente, 3, ano, mes, 20, base * random.uniform(0.01, 0.03))

            # --- despesas (proporcionais à renda) ---
            adicionar(id_cliente, 4, ano, mes, 10, base * random.uniform(0.22, 0.32))

            # dezembro tem mais gasto com comida e lazer (festas, viagens)
            fator_dezembro = 1.5 if mes == 12 else 1.0

            for _ in range(random.randint(4, 8)):
                adicionar(id_cliente, 5, ano, mes, random.randint(1, 28),
                          base * random.uniform(0.015, 0.03) * (1.2 if mes == 12 else 1.0))
            for _ in range(random.randint(2, 5)):
                adicionar(id_cliente, 6, ano, mes, random.randint(1, 28),
                          base * random.uniform(0.005, 0.015))
            for _ in range(random.randint(1, 4)):
                adicionar(id_cliente, 7, ano, mes, random.randint(1, 28),
                          base * random.uniform(0.01, 0.04) * fator_dezembro)
            if random.random() < 0.40:
                adicionar(id_cliente, 8, ano, mes, random.randint(1, 28),
                          base * random.uniform(0.01, 0.05))
            if random.random() < 0.30:
                adicionar(id_cliente, 9, ano, mes, 8, base * random.uniform(0.02, 0.06))
            for _ in range(random.randint(1, 3)):
                adicionar(id_cliente, 10, ano, mes, random.randint(1, 28),
                          base * random.uniform(0.002, 0.006))
    return transacoes


def gerar_emprestimos(clientes):
    emprestimos = []
    escolhidos = random.sample(clientes, 70)  # só alguns clientes têm empréstimo

    for id_emprestimo, (id_cliente, _, segmento, _, _) in enumerate(escolhidos, start=1):
        valor = round(SALARIO_BASE[segmento] * random.uniform(2, 8), 2)
        taxa = round(random.uniform(1.5, 4.5), 2)
        parcelas = random.choice([12, 24, 36, 48])
        contratacao = data_aleatoria(date(2025, 1, 1), date(2026, 6, 30))
        status = random.choices(["em_dia", "atrasado", "quitado"], weights=PESOS_STATUS[segmento])[0]
        emprestimos.append((id_emprestimo, id_cliente, valor, taxa, parcelas,
                            contratacao.isoformat(), status))
    return emprestimos


def main():
    CAMINHO_BANCO.parent.mkdir(exist_ok=True)
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.executescript(CAMINHO_SCHEMA.read_text(encoding="utf-8"))

    clientes = gerar_clientes()
    transacoes = gerar_transacoes(clientes)
    emprestimos = gerar_emprestimos(clientes)

    conexao.executemany("INSERT INTO clientes VALUES (?, ?, ?, ?, ?)", clientes)
    conexao.executemany("INSERT INTO categorias VALUES (?, ?, ?)", CATEGORIAS)
    conexao.executemany("INSERT INTO transacoes VALUES (?, ?, ?, ?, ?)", transacoes)
    conexao.executemany("INSERT INTO emprestimos VALUES (?, ?, ?, ?, ?, ?, ?)", emprestimos)
    conexao.commit()
    conexao.close()

    print(f"Banco criado em {CAMINHO_BANCO}")
    print(f"{len(clientes)} clientes | {len(transacoes)} transações | {len(emprestimos)} empréstimos")


if __name__ == "__main__":
    main()
