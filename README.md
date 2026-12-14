# 💰 Análise de Dados Financeiros com SQL e Python

Projeto de estudo que usa **SQL** para responder perguntas de negócio sobre um banco financeiro e **Python** (pandas + matplotlib) para organizar os resultados e gerar gráficos.

> ⚠️ **Todos os dados são fictícios**, gerados por um script com `random`. Nenhuma pessoa ou instituição real está envolvida.

## 🎯 Objetivo

Simular o trabalho de um analista em uma instituição financeira: pegar um banco com clientes, transações e empréstimos e responder perguntas como:

1. Como evoluem receita, despesa e saldo mês a mês?
2. Em quais categorias os clientes mais gastam?
3. Quem são os clientes com maior saldo acumulado?
4. Qual segmento tem mais inadimplência nos empréstimos?
5. Quanto cada segmento gasta, em média, por mês?
6. Em quais meses a despesa mais cresceu ou caiu?

## 🗄️ Modelo do banco (SQLite)

```
clientes ──< transacoes >── categorias
    │
    └──< emprestimos
```

| Tabela | O que guarda | Linhas |
|--------|--------------|--------|
| `clientes` | nome, segmento (Básico/Premium/Empresarial), cidade, data de cadastro | 200 |
| `categorias` | nome e tipo (receita ou despesa) | 10 |
| `transacoes` | cliente, categoria, data e valor (jan/2025 a out/2026) | 75.852 |
| `emprestimos` | valor, juros, parcelas, data e status (em_dia / atrasado / quitado) | 70 |

O esquema completo, com `PRIMARY KEY`, `FOREIGN KEY`, `CHECK` e índices, está em [`sql/01_schema.sql`](sql/01_schema.sql).

## 🧠 Conceitos de SQL praticados

- `JOIN` entre várias tabelas
- `GROUP BY` com funções de agregação (`SUM`, `AVG`, `COUNT`)
- `CASE WHEN` para somar receitas e despesas na mesma consulta
- **CTEs** (`WITH`) para organizar consultas em etapas
- **Funções de janela**: `SUM() OVER ()` para percentuais e `LAG()` para comparar com o mês anterior
- `strftime` para agrupar datas por mês

## 📁 Estrutura

```
analise-financeira-sql-python/
├── sql/
│   ├── 01_schema.sql                       # criação das tabelas
│   └── consultas/                          # uma pergunta de negócio por arquivo
│       ├── 01_receita_despesa_mensal.sql
│       ├── 02_gasto_por_categoria.sql
│       ├── 03_top_clientes_saldo.sql
│       ├── 04_inadimplencia_por_segmento.sql
│       ├── 05_gasto_medio_por_segmento.sql
│       └── 06_variacao_mensal_despesas.sql
├── src/
│   ├── gerar_dados.py                      # cria o banco com dados fictícios
│   └── analise.py                          # roda as consultas e gera os gráficos
├── tests/test_consultas.py                 # testa as consultas num banco mini
├── resultados/                             # CSV de cada consulta
├── images/                                 # gráficos gerados
└── requirements.txt
```

## ▶️ Como rodar

```bash
git clone https://github.com/SEU_USUARIO/analise-financeira-sql-python.git
cd analise-financeira-sql-python

python -m venv .venv
source .venv/bin/activate      
pip install -r requirements.txt

python src/gerar_dados.py        # 1) cria data/financeiro.db
python src/analise.py            # 2) roda as consultas e gera CSVs + gráficos
pytest                           # 3) (opcional) roda os testes
```

Também dá para abrir `data/financeiro.db` no [DB Browser for SQLite](https://sqlitebrowser.org/) e rodar os arquivos `.sql` direto por lá.

## 📊 Resultados

### Receita x despesa

A receita fica em torno de R$ 1,25 milhão por mês e a despesa em torno de R$ 640 mil, então o saldo é positivo em todos os meses. O único pico de despesa é em **dezembro/2025: R$ 710 mil, alta de 10,5%** sobre novembro, seguido de queda de 7,5% em janeiro (consulta 06).

![Receita x despesa](analise-financeira-sql-python/images/01_receita_despesa_mensal.png)

### Onde o dinheiro é gasto

Moradia (50,1%) e alimentação (25,4%) somam mais de 75% de todas as despesas. Lazer vem em terceiro, com 12,1%.

![Gasto por categoria](analise-financeira-sql-python/images/02_gasto_por_categoria.png
)

### Inadimplência

| Segmento | Empréstimos | Atrasados | Taxa |
|----------|-------------|-----------|------|
| Básico | 38 | 7 | 18,4% |
| Premium | 24 | 4 | 16,7% |
| Empresarial | 8 | 0 | 0,0% |

![Inadimplência por segmento](analise-financeira-sql-python/images/03_inadimplencia_por_segmento.png)

### Outros destaques

- O gasto médio mensal por cliente é de **R$ 9.104** no Empresarial, **R$ 4.631** no Premium e **R$ 1.536** no Básico (consulta 05).
- Os 10 clientes com maior saldo acumulado são todos do segmento Empresarial, com saldos entre R$ 194 mil e R$ 212 mil (consulta 03).

### ⚠️ Limitações

- Os dados são **sintéticos**: os padrões (pico em dezembro, inadimplência maior no segmento Básico) foram colocados de propósito no gerador, então os resultados ilustram as técnicas de análise, não o comportamento de clientes reais.
- O segmento Empresarial tem só 8 empréstimos, então a taxa de 0% não é estatisticamente confiável.

## ✅ Testes

Os testes em `tests/test_consultas.py` criam um banco minúsculo em memória, com poucos registros em que dá para conferir o resultado na mão (por exemplo, receita de janeiro = 6.000), e verificam se cada consulta SQL devolve os valores esperados.

## 📚 O que aprendi

- Modelar um banco relacional e proteger os dados com `CHECK` e chaves estrangeiras.
- Escrever consultas mais avançadas com CTEs e funções de janela.
- Testar SQL, não só código Python.
- Contar uma história com os dados: cada gráfico responde a uma pergunta, e os limites da análise ficam explícitos.

## 🔮 Próximos passos

- [ ] Montar um dashboard interativo (Streamlit ou Power BI)
- [ ] Calcular a evolução da inadimplência ao longo do tempo
- [ ] Segmentar clientes com RFM ou clusterização (scikit-learn)
- [ ] Migrar o banco para PostgreSQL

## 👤 Autor

Luiz Garbeloto — estudante de Data Scienci na Fiap ·
