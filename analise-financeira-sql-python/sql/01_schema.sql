-- Esquema do banco financeiro FICTÍCIO (SQLite)

DROP TABLE IF EXISTS emprestimos;
DROP TABLE IF EXISTS transacoes;
DROP TABLE IF EXISTS categorias;
DROP TABLE IF EXISTS clientes;

CREATE TABLE clientes (
    id_cliente     INTEGER PRIMARY KEY,
    nome           TEXT NOT NULL,
    segmento       TEXT NOT NULL CHECK (segmento IN ('Básico', 'Premium', 'Empresarial')),
    cidade         TEXT NOT NULL,
    data_cadastro  DATE NOT NULL
);

CREATE TABLE categorias (
    id_categoria  INTEGER PRIMARY KEY,
    nome          TEXT NOT NULL,
    tipo          TEXT NOT NULL CHECK (tipo IN ('receita', 'despesa'))
);

CREATE TABLE transacoes (
    id_transacao  INTEGER PRIMARY KEY,
    id_cliente    INTEGER NOT NULL REFERENCES clientes (id_cliente),
    id_categoria  INTEGER NOT NULL REFERENCES categorias (id_categoria),
    data          DATE NOT NULL,
    valor         REAL NOT NULL CHECK (valor > 0)
);

CREATE TABLE emprestimos (
    id_emprestimo       INTEGER PRIMARY KEY,
    id_cliente          INTEGER NOT NULL REFERENCES clientes (id_cliente),
    valor_contratado    REAL NOT NULL CHECK (valor_contratado > 0),
    taxa_juros_mensal   REAL NOT NULL,   -- em % ao mês
    parcelas            INTEGER NOT NULL,
    data_contratacao    DATE NOT NULL,
    status              TEXT NOT NULL CHECK (status IN ('em_dia', 'atrasado', 'quitado'))
);

-- índices para acelerar os JOINs e filtros por data
CREATE INDEX idx_transacoes_cliente ON transacoes (id_cliente);
CREATE INDEX idx_transacoes_data ON transacoes (data);
CREATE INDEX idx_emprestimos_cliente ON emprestimos (id_cliente);
